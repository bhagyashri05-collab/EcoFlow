# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class EcoflowBom(models.Model):
    _name = 'ecoflow.bom'
    _description = 'EcoFlow Bill of Materials'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'product_id, version desc'

    name = fields.Char(
        string='BOM Reference',
        compute='_compute_name',
        store=True
    )
    product_id = fields.Many2one(
        'ecoflow.product',
        string='Product',
        required=True,
        ondelete='cascade',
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
    
    line_ids = fields.One2many(
        'ecoflow.bom.line',
        'bom_id',
        string='BOM Lines',
        copy=True
    )
    operation_ids = fields.One2many(
        'ecoflow.bom.operation',
        'bom_id',
        string='Operations',
        copy=True
    )
    
    # Relational fields
    eco_ids = fields.One2many(
        'ecoflow.eco',
        'bom_id',
        string='ECO Records'
    )

    _sql_constraints = [
        ('product_version_unique', 'unique(product_id, version)', 
         'Product and version combination must be unique for BOM!')
    ]

    @api.depends('product_id', 'version')
    def _compute_name(self):
        """Compute BOM reference name"""
        for record in self:
            if record.product_id:
                record.name = f"{record.product_id.name} - BOM v{record.version}"
            else:
                record.name = f"BOM v{record.version}"

    def write(self, vals):
        """Override write to enforce read-only rule for active/archived BOMs"""
        for record in self:
            if record.status in ('active', 'archived'):
                # Allow only specific fields to be modified
                allowed_fields = {'status', 'message_ids', 'activity_ids', 'message_follower_ids'}
                modified_fields = set(vals.keys())
                
                if not modified_fields.issubset(allowed_fields):
                    raise UserError(
                        f"Cannot directly edit {record.status} BOMs. "
                        f"Please use ECO (Engineering Change Order) process to modify this BOM."
                    )
        
        return super(EcoflowBom, self).write(vals)

    def action_activate(self):
        """Activate the BOM"""
        for record in self:
            if record.status == 'draft':
                record.status = 'active'

    def action_archive_bom(self):
        """Archive the BOM"""
        for record in self:
            if record.status == 'active':
                record.status = 'archived'

    def copy(self, default=None):
        """Override copy to increment version"""
        default = dict(default or {})
        default['version'] = self.version + 1
        default['status'] = 'draft'
        return super(EcoflowBom, self).copy(default)


class EcoflowBomLine(models.Model):
    _name = 'ecoflow.bom.line'
    _description = 'EcoFlow BOM Line'
    _order = 'sequence, id'

    sequence = fields.Integer(string='Sequence', default=10)
    bom_id = fields.Many2one(
        'ecoflow.bom',
        string='BOM',
        required=True,
        ondelete='cascade'
    )
    product_id = fields.Many2one(
        'ecoflow.product',
        string='Component',
        required=True
    )
    quantity = fields.Float(
        string='Quantity',
        default=1.0,
        required=True,
        digits='Product Unit of Measure'
    )
    uom_id = fields.Many2one(
        'uom.uom',
        string='Unit of Measure',
        required=True
    )
    notes = fields.Text(string='Notes')

    _sql_constraints = [
        ('quantity_positive', 'CHECK(quantity > 0)', 'Quantity must be positive!')
    ]


class EcoflowBomOperation(models.Model):
    _name = 'ecoflow.bom.operation'
    _description = 'EcoFlow BOM Operation'
    _order = 'sequence, id'

    sequence = fields.Integer(string='Sequence', default=10)
    bom_id = fields.Many2one(
        'ecoflow.bom',
        string='BOM',
        required=True,
        ondelete='cascade'
    )
    name = fields.Char(string='Operation Name', required=True)
    workcenter_id = fields.Many2one(
        'mrp.workcenter',
        string='Work Center'
    )
    duration = fields.Float(
        string='Duration (minutes)',
        default=0.0
    )
    notes = fields.Text(string='Notes')

    _sql_constraints = [
        ('duration_positive', 'CHECK(duration >= 0)', 'Duration cannot be negative!')
    ]
