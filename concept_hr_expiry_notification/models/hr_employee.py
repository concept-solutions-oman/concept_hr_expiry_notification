from odoo import models, fields, api, _
from datetime import date, timedelta

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    # passport_expiry_date is inherited from hr_employee_passport
    
    # Ensure visa_expire has tracking
    visa_expire = fields.Date(tracking=True)

    def cron_send_expiry_notifications(self):
        """Called by Cron to check for document expirations in 30 days."""
        today = date.today()
        notification_date = today + timedelta(days=30)
        
        employees = self.search([
            '|', '|',
            ('visa_expire', '=', notification_date),
            ('id_expiry_date', '=', notification_date),
            ('passport_expiry_date', '=', notification_date)
        ])
        
        for employee in employees:
            self._send_discuss_notification(employee, notification_date)

    def _get_or_create_hr_channel(self):
        """Helper to get or create a Discuss channel for HR notifications."""
        channel_name = _("HR Expiry Notifications")
        # In Odoo 17+, it is discuss.channel. In 16 and below, it is mail.channel.
        # Based on manifest 17.0, we use discuss.channel.
        ChannelModel = self.env['discuss.channel']
        channel = ChannelModel.search([('name', '=', channel_name)], limit=1)
        if not channel:
            channel = ChannelModel.create({
                'name': channel_name,
                'channel_type': 'channel',
                'group_public_id': self.env.ref('hr.group_hr_user').id,
            })
        return channel

    def _send_discuss_notification(self, employee, notification_date):
        """Send an activity and message to the employee whose document is expiring."""
        expiring = []
        if employee.visa_expire == notification_date:
            expiring.append(_("Visa"))
        if hasattr(employee, 'id_expiry_date') and employee.id_expiry_date == notification_date:
            expiring.append(_("ID"))
        if employee.passport_expiry_date == notification_date:
            expiring.append(_("Passport"))
            
        if not expiring:
            return

        detail_list = ", ".join(expiring)
        message = _("⚠️ **Expiry Alert**: The **%s** for employee **%s** will expire on **%s** (in 30 days).") % (
            detail_list, employee.name, notification_date
        )
        activity_summary = _("Expiry Alert: %s") % detail_list
        
        # Assign activity to the employee themselves or their manager (whom they work for)
        assigned_user = employee.user_id or employee.parent_id.user_id
        
        if assigned_user:
            # Create an activity for the employee
            employee.activity_schedule(
                'mail.mail_activity_data_todo',
                summary=activity_summary,
                note=message,
                user_id=assigned_user.id
            )
            # Send message to the employee's Discuss Inbox
            employee.message_post(
                body=message,
                partner_ids=assigned_user.partner_id.ids,
                message_type='comment',
                subtype_xmlid='mail.mt_comment'
            )
        else:
            # Fallback: Notify all HR Officers/Managers if employee has no user account
            hr_group = self.env.ref('hr.group_hr_user', raise_if_not_found=False)
            if hr_group:
                hr_partners = hr_group.users.mapped('partner_id')
                if hr_partners:
                    employee.message_post(
                        body=message,
                        partner_ids=hr_partners.ids,
                        message_type='comment',
                        subtype_xmlid='mail.mt_comment'
                    )
