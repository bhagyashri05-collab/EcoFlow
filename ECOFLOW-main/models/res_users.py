# -*- coding: utf-8 -*-

from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    ecoflow_admin = fields.Boolean(
        string='EcoFlow Admin',
        compute='_compute_ecoflow_roles',
        inverse='_inverse_ecoflow_roles',
    )
    ecoflow_engineering = fields.Boolean(
        string='EcoFlow Engineering',
        compute='_compute_ecoflow_roles',
        inverse='_inverse_ecoflow_roles',
    )
    ecoflow_approver = fields.Boolean(
        string='EcoFlow Approver',
        compute='_compute_ecoflow_roles',
        inverse='_inverse_ecoflow_roles',
    )
    ecoflow_operations = fields.Boolean(
        string='EcoFlow Operations',
        compute='_compute_ecoflow_roles',
        inverse='_inverse_ecoflow_roles',
    )

    @api.depends('groups_id')
    def _compute_ecoflow_roles(self):
        admin = self.env.ref('ecoflow.group_ecoflow_admin', raise_if_not_found=False)
        engineering = self.env.ref('ecoflow.group_ecoflow_engineering', raise_if_not_found=False)
        approver = self.env.ref('ecoflow.group_ecoflow_approver', raise_if_not_found=False)
        operations = self.env.ref('ecoflow.group_ecoflow_operations', raise_if_not_found=False)
        for user in self:
            g = user.groups_id
            user.ecoflow_admin = bool(admin and admin in g)
            user.ecoflow_engineering = bool(engineering and engineering in g)
            user.ecoflow_approver = bool(approver and approver in g)
            user.ecoflow_operations = bool(operations and operations in g)

    def _inverse_ecoflow_roles(self):
        admin = self.env.ref('ecoflow.group_ecoflow_admin', raise_if_not_found=False)
        engineering = self.env.ref('ecoflow.group_ecoflow_engineering', raise_if_not_found=False)
        approver = self.env.ref('ecoflow.group_ecoflow_approver', raise_if_not_found=False)
        operations = self.env.ref('ecoflow.group_ecoflow_operations', raise_if_not_found=False)
        for user in self:
            g = user.groups_id
            commands = []
            if admin:
                if user.ecoflow_admin and admin not in g:
                    commands.append((4, admin.id))
                elif not user.ecoflow_admin and admin in g:
                    commands.append((3, admin.id))
            if engineering:
                if user.ecoflow_engineering and engineering not in g:
                    commands.append((4, engineering.id))
                elif not user.ecoflow_engineering and engineering in g:
                    commands.append((3, engineering.id))
            if approver:
                if user.ecoflow_approver and approver not in g:
                    commands.append((4, approver.id))
                elif not user.ecoflow_approver and approver in g:
                    commands.append((3, approver.id))
            if operations:
                if user.ecoflow_operations and operations not in g:
                    commands.append((4, operations.id))
                elif not user.ecoflow_operations and operations in g:
                    commands.append((3, operations.id))
            if commands:
                user.sudo().write({'groups_id': commands})
