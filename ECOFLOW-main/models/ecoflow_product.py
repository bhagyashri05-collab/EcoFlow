# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class EcoflowProduct(models.Model):
    _name = 'ecoflow.product'
    _description = 'EcoFlow Product'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(
        string='Product Name',
        required=True,
        tracking=True
    )
    sale_price = fields.Float(
        string='Sale Price',
        digits='Product Price',
        tracking=True
    )
    cost_price = fields.Float(
        string='Cost Price',
        digits='Product Price',
        tracking=True
    )
    version = fields.Integer(
        string='Version',
        readonly=True,
        default=1,
        copy=False,
        tracking=True
    )
    status = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('archived', 'Archived')
    ], string='Status', default='draft', required=True, tracking=True)
    
    attachment_ids = fields.Many2many(
        'ir.attachment',
        'ecoflow_product_attachment_rel',
        'product_id',
        'attachment_id',
        string='Attachments'
    )
    
    # Relational fields
    bom_ids = fields.One2many(
        'ecoflow.bom',
        'product_id',
        string='Bills of Materials'
    )
    eco_ids = fields.One2many(
        'ecoflow.eco',
        'product_id',
        string='ECO Records'
    )

    _sql_constraints = [
        ('name_unique', 'unique(name, version)', 'Product name and version combination must be unique!')
    ]


    def write(self, vals):
        """Override write to enforce read-only rule for active/archived products"""
        for record in self:
            if record.status in ('active', 'archived'):
                # Allow only specific fields to be modified
                allowed_fields = {'status', 'message_ids', 'activity_ids', 'message_follower_ids'}
                modified_fields = set(vals.keys())
                
                if not modified_fields.issubset(allowed_fields):
                    raise UserError(
                        f"Cannot directly edit {record.status} products. "
                        f"Please use ECO (Engineering Change Order) process to modify this product."
                    )
        
        return super(EcoflowProduct, self).write(vals)

    def action_activate(self):
        """Activate the product"""
        for record in self:
            if record.status == 'draft':
                record.status = 'active'

    def action_archive_product(self):
        """Archive the product"""
        for record in self:
            if record.status == 'active':
                record.status = 'archived'

    def copy(self, default=None):
        """Override copy to increment version"""
        default = dict(default or {})
        default['version'] = self.version + 1
        default['status'] = 'draft'
        return super(EcoflowProduct, self).copy(default)
