# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError
import json


class EcoflowEco(models.Model):
    _name = 'ecoflow.eco'
    _description = 'Engineering Change Order (ECO)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='ECO Reference',
        required=True,
        copy=False,
        readonly=True,
        default='New',
        tracking=True
    )
    eco_type = fields.Selection([
        ('product', 'Product Change'),
        ('bom', 'BOM Change')
    ], string='ECO Type', required=True, tracking=True)
    
    product_id = fields.Many2one(
        'ecoflow.product',
        string='Product',
        ondelete='cascade',
        tracking=True
    )
    bom_id = fields.Many2one(
        'ecoflow.bom',
        string='BOM',
        ondelete='cascade',
        tracking=True
    )
    
    stage = fields.Selection([
        ('new', 'New'),
        ('approval', 'Pending Approval'),
        ('done', 'Done')
    ], string='Stage', default='new', required=True, tracking=True)
    
    proposed_data = fields.Text(
        string='Proposed Changes',
        help='JSON formatted data containing the proposed changes'
    )
    proposed_data_json = fields.Json(
        string='Proposed Changes (JSON)',
        help='Structured JSON data for proposed changes'
    )
    
    applied = fields.Boolean(
        string='Applied',
        default=False,
        readonly=True,
        copy=False,
        tracking=True
    )
    
    description = fields.Html(
        string='Description',
        help='Detailed description of the changes'
    )
    reason = fields.Text(
        string='Reason for Change',
        tracking=True
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Responsible',
        default=lambda self: self.env.user,
        tracking=True
    )
    
    date_created = fields.Datetime(
        string='Creation Date',
        default=fields.Datetime.now,
        readonly=True
    )
    effective_date = fields.Date(
        string='Effective Date',
        help='Date when this change will become effective',
        tracking=True
    )
    date_applied = fields.Datetime(
        string='Applied Date',
        readonly=True,
        copy=False
    )
    
    rejection_reason = fields.Text(
        string='Rejection Reason',
        help='Reason provided by approver for rejecting this ECO',
        tracking=True
    )
    
    is_rejected = fields.Boolean(
        string='Is Rejected',
        compute='_compute_is_rejected',
        store=True
    )
    
    # Comparison fields for Product ECO
    current_product_name = fields.Char(
        string='Current Product Name',
        compute='_compute_product_comparison',
        store=False
    )
    current_product_sale_price = fields.Float(
        string='Current Sale Price',
        compute='_compute_product_comparison',
        store=False
    )
    current_product_cost_price = fields.Float(
        string='Current Cost Price',
        compute='_compute_product_comparison',
        store=False
    )
    current_product_version = fields.Integer(
        string='Current Version',
        compute='_compute_product_comparison',
        store=False
    )
    proposed_product_name = fields.Char(
        string='Proposed Product Name',
        compute='_compute_product_comparison',
        store=False
    )
    proposed_product_sale_price = fields.Float(
        string='Proposed Sale Price',
        compute='_compute_product_comparison',
        store=False
    )
    proposed_product_cost_price = fields.Float(
        string='Proposed Cost Price',
        compute='_compute_product_comparison',
        store=False
    )
    
    # Comparison fields for BOM ECO
    current_bom_lines_count = fields.Integer(
        string='Current BOM Lines',
        compute='_compute_bom_comparison',
        store=False
    )
    current_bom_operations_count = fields.Integer(
        string='Current BOM Operations',
        compute='_compute_bom_comparison',
        store=False
    )
    proposed_bom_lines_count = fields.Integer(
        string='Proposed BOM Lines',
        compute='_compute_bom_comparison',
        store=False
    )
    proposed_bom_operations_count = fields.Integer(
        string='Proposed BOM Operations',
        compute='_compute_bom_comparison',
        store=False
    )
    
    comparison_data_html = fields.Html(
        string='Comparison Data',
        compute='_compute_comparison_data_html',
        store=False
    )

    @api.model
    def create(self, vals):
        """Override create to generate sequence"""
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('ecoflow.eco') or 'New'
        return super(EcoflowEco, self).create(vals)
    
    @api.depends('stage', 'rejection_reason')
    def _compute_is_rejected(self):
        """Compute if ECO was rejected (stage is new but has rejection reason)"""
        for record in self:
            record.is_rejected = bool(record.rejection_reason) and record.stage == 'new'
    
    @api.depends('product_id', 'proposed_data', 'proposed_data_json')
    def _compute_product_comparison(self):
        """Compute current vs proposed product values"""
        for record in self:
            if record.eco_type == 'product' and record.product_id:
                # Current values
                record.current_product_name = record.product_id.name or ''
                record.current_product_sale_price = record.product_id.sale_price or 0.0
                record.current_product_cost_price = record.product_id.cost_price or 0.0
                record.current_product_version = record.product_id.version or 1
                
                # Proposed values
                proposed = record.get_proposed_data_as_dict()
                record.proposed_product_name = proposed.get('name', record.product_id.name or '')
                record.proposed_product_sale_price = proposed.get('sale_price', record.product_id.sale_price or 0.0)
                record.proposed_product_cost_price = proposed.get('cost_price', record.product_id.cost_price or 0.0)
            else:
                record.current_product_name = ''
                record.current_product_sale_price = 0.0
                record.current_product_cost_price = 0.0
                record.current_product_version = 0
                record.proposed_product_name = ''
                record.proposed_product_sale_price = 0.0
                record.proposed_product_cost_price = 0.0
    
    @api.depends('bom_id', 'proposed_data', 'proposed_data_json')
    def _compute_bom_comparison(self):
        """Compute current vs proposed BOM values"""
        for record in self:
            if record.eco_type == 'bom' and record.bom_id:
                # Current values
                record.current_bom_lines_count = len(record.bom_id.line_ids) if record.bom_id.line_ids else 0
                record.current_bom_operations_count = len(record.bom_id.operation_ids) if record.bom_id.operation_ids else 0
                
                # Proposed values
                proposed = record.get_proposed_data_as_dict()
                proposed_lines = proposed.get('lines', [])
                proposed_operations = proposed.get('operations', [])
                record.proposed_bom_lines_count = len(proposed_lines) if proposed_lines else record.current_bom_lines_count
                record.proposed_bom_operations_count = len(proposed_operations) if proposed_operations else record.current_bom_operations_count
            else:
                record.current_bom_lines_count = 0
                record.current_bom_operations_count = 0
                record.proposed_bom_lines_count = 0
                record.proposed_bom_operations_count = 0
    
    @api.depends('eco_type', 'product_id', 'bom_id', 'proposed_data', 'proposed_data_json')
    def _compute_comparison_data_html(self):
        """Generate HTML comparison table"""
        for record in self:
            html_content = ""
            if record.eco_type == 'product' and record.product_id:
                proposed = record.get_proposed_data_as_dict()
                html_content = f"""
                <table class="table table-bordered">
                    <thead>
                        <tr style="background-color: #f0f0f0;">
                            <th style="padding: 8px; border: 1px solid #ddd;">Field</th>
                            <th style="padding: 8px; border: 1px solid #ddd; background-color: #fff3cd;">Current Value</th>
                            <th style="padding: 8px; border: 1px solid #ddd; background-color: #d1ecf1;">Proposed Value</th>
                            <th style="padding: 8px; border: 1px solid #ddd;">Change</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Product Name</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{record.product_id.name or 'N/A'}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{proposed.get('name', record.product_id.name or 'N/A')}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{'<span style="color: green;">✓ Changed</span>' if proposed.get('name') and proposed.get('name') != record.product_id.name else '<span style="color: gray;">No change</span>'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Sale Price</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${record.product_id.sale_price or 0.0:.2f}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${proposed.get('sale_price', record.product_id.sale_price or 0.0):.2f}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{'<span style="color: green;">✓ Changed</span>' if proposed.get('sale_price') and proposed.get('sale_price') != record.product_id.sale_price else '<span style="color: gray;">No change</span>'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Cost Price</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${record.product_id.cost_price or 0.0:.2f}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${proposed.get('cost_price', record.product_id.cost_price or 0.0):.2f}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{'<span style="color: green;">✓ Changed</span>' if proposed.get('cost_price') and proposed.get('cost_price') != record.product_id.cost_price else '<span style="color: gray;">No change</span>'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Version</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">v{record.product_id.version or 1}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">v{(record.product_id.version or 1) + 1}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;"><span style="color: blue;">New version will be created</span></td>
                        </tr>
                    </tbody>
                </table>
                """
            elif record.eco_type == 'bom' and record.bom_id:
                proposed = record.get_proposed_data_as_dict()
                current_lines = record.bom_id.line_ids or []
                proposed_lines = proposed.get('lines', [])
                current_ops = record.bom_id.operation_ids or []
                proposed_ops = proposed.get('operations', [])
                
                html_content = f"""
                <table class="table table-bordered">
                    <thead>
                        <tr style="background-color: #f0f0f0;">
                            <th style="padding: 8px; border: 1px solid #ddd;">Field</th>
                            <th style="padding: 8px; border: 1px solid #ddd; background-color: #fff3cd;">Current Value</th>
                            <th style="padding: 8px; border: 1px solid #ddd; background-color: #d1ecf1;">Proposed Value</th>
                            <th style="padding: 8px; border: 1px solid #ddd;">Change</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>BOM Lines</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{len(current_lines)} lines</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{len(proposed_lines) if proposed_lines else len(current_lines)} lines</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{'<span style="color: green;">✓ Changed</span>' if proposed_lines and len(proposed_lines) != len(current_lines) else '<span style="color: gray;">No change</span>'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>BOM Operations</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{len(current_ops)} operations</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{len(proposed_ops) if proposed_ops else len(current_ops)} operations</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{'<span style="color: green;">✓ Changed</span>' if proposed_ops and len(proposed_ops) != len(current_ops) else '<span style="color: gray;">No change</span>'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Version</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">v{record.bom_id.version or 1}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">v{(record.bom_id.version or 1) + 1}</td>
                            <td style="padding: 8px; border: 1px solid #ddd;"><span style="color: blue;">New version will be created</span></td>
                        </tr>
                    </tbody>
                </table>
                """
            record.comparison_data_html = html_content

    @api.constrains('eco_type', 'product_id', 'bom_id')
    def _check_eco_type_consistency(self):
        """Ensure the correct reference is set based on ECO type"""
        for record in self:
            if record.eco_type == 'product' and not record.product_id:
                raise ValidationError("Product must be set for Product Change ECO type.")
            if record.eco_type == 'bom' and not record.bom_id:
                raise ValidationError("BOM must be set for BOM Change ECO type.")
            if record.eco_type == 'product' and record.bom_id:
                raise ValidationError("BOM should not be set for Product Change ECO type.")
            if record.eco_type == 'bom' and record.product_id:
                raise ValidationError("Product should not be set for BOM Change ECO type.")

    @api.constrains('stage', 'applied')
    def _check_stage_applied_consistency(self):
        """Ensure applied ECOs cannot be modified"""
        for record in self:
            if record.applied and record.stage != 'done':
                raise ValidationError("Applied ECOs must be in 'Done' stage.")

    @api.onchange('eco_type')
    def _onchange_eco_type(self):
        """Clear inappropriate fields when ECO type changes"""
        if self.eco_type == 'product':
            self.bom_id = False
        elif self.eco_type == 'bom':
            self.product_id = False

    def write(self, vals):
        """Prevent modification of applied ECOs"""
        for record in self:
            if record.applied:
                # Only allow modification of certain fields
                allowed_fields = {'message_ids', 'activity_ids', 'message_follower_ids'}
                modified_fields = set(vals.keys())
                if not modified_fields.issubset(allowed_fields):
                    raise UserError("Cannot modify an ECO that has already been applied.")
        return super(EcoflowEco, self).write(vals)

    def action_submit_for_approval(self):
        """Move ECO to approval stage"""
        for record in self:
            if record.stage != 'new':
                raise UserError("Only ECOs in 'New' stage can be submitted for approval.")
            if record.applied:
                raise UserError("Cannot submit an already applied ECO.")
            
            # Validate that proposed data exists
            if not record.proposed_data and not record.proposed_data_json:
                raise UserError("Cannot submit ECO without proposed changes.")
            
            record.write({
                'stage': 'approval'
            })
            record.message_post(body="ECO submitted for approval.")
            
            # Send email notification to approvers
            record._send_approval_notification()

    def action_reset_to_new(self):
        """Reset ECO back to new stage"""
        for record in self:
            if record.applied:
                raise UserError("Cannot reset an already applied ECO.")
            if record.stage != 'approval':
                raise UserError("Only ECOs in 'Approval' stage can be reset to 'New'.")
            
            record.write({
                'stage': 'new'
            })
            record.message_post(body="ECO reset to 'New' stage.")

    def action_approve_and_apply(self):
        """
        Approve and apply the ECO.
        This is the main business logic that creates new versions and archives old ones.
        """
        for record in self:
            # Safety checks
            if record.stage != 'approval':
                raise UserError("Only ECOs in 'Approval' stage can be applied.")
            if record.applied:
                raise UserError("This ECO has already been applied.")
            
            # Apply the ECO with transaction safety
            try:
                # Apply the ECO based on type
                if record.eco_type == 'product':
                    record._apply_product_eco()
                elif record.eco_type == 'bom':
                    record._apply_bom_eco()
                
                # Mark as applied and done
                record.write({
                    'stage': 'done',
                    'applied': True,
                    'date_applied': fields.Datetime.now()
                })
                record.message_post(body="ECO approved and applied successfully.")
                
                # Send email notification to the engineer who created the ECO
                record._send_approval_success_notification()
                
            except UserError:
                # Re-raise UserErrors (they have clear messages)
                raise
            except Exception as e:
                # Catch any other errors and provide clear message
                # Transaction will rollback automatically
                raise UserError(
                    f"Failed to apply ECO: {str(e)}\n\n"
                    f"The operation has been rolled back. Please check your proposed changes and try again."
                )

    def _apply_product_eco(self):
        """
        Apply product ECO:
        1. Create new product version with proposed changes
        2. Archive the old version
        """
        self.ensure_one()
        
        if not self.product_id:
            raise UserError("No product specified for this ECO.")
        
        old_product = self.product_id
        
        # Ensure the old product is active
        if old_product.status != 'active':
            raise UserError("Can only apply ECO to active products.")
        
        # Get proposed changes
        proposed_changes = self.get_proposed_data_as_dict()
        
        # Create new version by copying the old product (using sudo to allow approvers to create products during ECO approval)
        new_product = old_product.sudo().copy()
        
        # Apply proposed changes to the new version (using sudo for approvers)
        if proposed_changes:
            # Filter out fields that shouldn't be updated
            update_vals = {}
            allowed_fields = {'name', 'sale_price', 'cost_price'}
            
            for field, value in proposed_changes.items():
                if field in allowed_fields:
                    update_vals[field] = value
            
            if update_vals:
                new_product.sudo().write(update_vals)
        
        # Activate the new version (using sudo for approvers)
        new_product.sudo().action_activate()
        
        # Archive the old version (using sudo to bypass write restrictions)
        old_product.sudo().write({'status': 'archived'})
        
        # Log the change
        self.message_post(
            body=f"Product ECO applied: Created new version {new_product.version} "
                 f"and archived version {old_product.version}."
        )

    def _apply_bom_eco(self):
        """
        Apply BOM ECO:
        1. Create new BOM version with proposed changes
        2. Archive the old version
        """
        self.ensure_one()
        
        if not self.bom_id:
            raise UserError("No BOM specified for this ECO.")
        
        old_bom = self.bom_id
        
        # Ensure the old BOM is active
        if old_bom.status != 'active':
            raise UserError("Can only apply ECO to active BOMs.")
        
        # Get proposed changes
        proposed_changes = self.get_proposed_data_as_dict()
        
        # Create new version by copying the old BOM (using sudo to allow approvers to create BOMs during ECO approval)
        new_bom = old_bom.sudo().copy()
        
        # Apply proposed changes to the new version (using sudo for approvers)
        if proposed_changes:
            # Handle BOM-specific changes
            # This is a simplified version - in production you might want more sophisticated logic
            update_vals = {}
            
            # Handle simple field updates
            if 'product_id' in proposed_changes:
                update_vals['product_id'] = proposed_changes['product_id']
            
            # Handle line changes (simplified - you can extend this)
            if 'lines' in proposed_changes:
                # Clear existing lines and add new ones (using sudo for approvers)
                new_bom.sudo().line_ids.unlink()
                for idx, line_data in enumerate(proposed_changes['lines']):
                    try:
                        self.env['ecoflow.bom.line'].sudo().create({
                            'bom_id': new_bom.id,
                            **line_data
                        })
                    except Exception as e:
                        raise UserError(
                            f"Failed to create BOM line {idx + 1}: {str(e)}\n"
                            f"Please check that all required fields are provided (product_id, quantity, uom_id)."
                        )
            
            # Handle operation changes
            if 'operations' in proposed_changes:
                # Clear existing operations and add new ones (using sudo for approvers)
                new_bom.sudo().operation_ids.unlink()
                for idx, op_data in enumerate(proposed_changes['operations']):
                    try:
                        self.env['ecoflow.bom.operation'].sudo().create({
                            'bom_id': new_bom.id,
                            **op_data
                        })
                    except Exception as e:
                        raise UserError(
                            f"Failed to create BOM operation {idx + 1}: {str(e)}\n"
                            f"Please check that all required fields are provided (name)."
                        )
            
            if update_vals:
                new_bom.sudo().write(update_vals)
        
        # Activate the new version (using sudo for approvers)
        new_bom.sudo().action_activate()
        
        # Archive the old version (using sudo to bypass write restrictions)
        old_bom.sudo().write({'status': 'archived'})
        
        # Log the change
        self.message_post(
            body=f"BOM ECO applied: Created new version {new_bom.version} "
                 f"and archived version {old_bom.version}."
        )

    def action_reject(self):
        """Reject the ECO and notify the engineer"""
        for record in self:
            if record.stage != 'approval':
                raise UserError("Only ECOs in 'Approval' stage can be rejected.")
            if record.applied:
                raise UserError("Cannot reject an already applied ECO.")
            
            # Use rejection_reason from record, or default message
            rejection_reason = record.rejection_reason or 'No reason provided by approver.'
            
            record.write({
                'stage': 'new',
                'rejection_reason': rejection_reason
            })
            
            # Notify the engineer (user who created the ECO) via message - using clean text format
            notification_body = (
                f"❌ ECO Rejected\n\n"
                f"Rejected by: {self.env.user.name}\n"
                f"Rejection Reason: {rejection_reason}\n\n"
                f"Please review the reason, make necessary changes, and resubmit for approval."
            )
            
            if record.user_id and record.user_id.partner_id:
                record.message_post(
                    body=notification_body,
                    partner_ids=[record.user_id.partner_id.id],
                    subtype_xmlid='mail.mt_comment',
                    subject=f"ECO {record.name} Rejected"
                )
            
            # Log the rejection in audit trail
            record.message_post(body=f"ECO rejected by {self.env.user.name}. Reason: {rejection_reason}")
            
            # Send email notification to the engineer
            record._send_rejection_notification()

    def set_proposed_data_from_dict(self, data_dict):
        """Helper method to set proposed data from a dictionary"""
        self.ensure_one()
        self.proposed_data = json.dumps(data_dict, indent=2)
        self.proposed_data_json = data_dict

    def get_proposed_data_as_dict(self):
        """Helper method to get proposed data as a dictionary"""
        self.ensure_one()
        if self.proposed_data_json:
            return self.proposed_data_json
        elif self.proposed_data:
            try:
                return json.loads(self.proposed_data)
            except json.JSONDecodeError:
                return {}
        return {}

    # ========== EMAIL NOTIFICATION METHODS ==========
    
    def _send_approval_notification(self):
        """Send email notification to approvers when ECO is submitted for approval"""
        self.ensure_one()
        
        # Get all users in the Approver group
        approver_group = self.env.ref('ecoflow.group_ecoflow_approver', raise_if_not_found=False)
        if not approver_group:
            return  # Silently skip if group doesn't exist
        
        approvers = approver_group.users
        if not approvers:
            return  # No approvers to notify
        
        # Prepare email content
        eco_type_label = dict(self._fields['eco_type'].selection).get(self.eco_type)
        target_name = self.product_id.name if self.eco_type == 'product' else self.bom_id.name
        
        # Build the email body with clean HTML
        email_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background-color: #007bff; color: white; padding: 20px; border-radius: 5px 5px 0 0;">
                <h2 style="margin: 0;">🔔 ECO Submitted for Approval</h2>
            </div>
            <div style="background-color: #f8f9fa; padding: 20px; border: 1px solid #dee2e6; border-top: none;">
                <p style="font-size: 16px; margin-top: 0;">Hello,</p>
                <p>A new Engineering Change Order has been submitted and requires your approval.</p>
                
                <div style="background-color: white; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold; width: 40%;">ECO Reference:</td>
                            <td style="padding: 8px 0;">{self.name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">ECO Type:</td>
                            <td style="padding: 8px 0;">{eco_type_label}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Target:</td>
                            <td style="padding: 8px 0;">{target_name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Submitted By:</td>
                            <td style="padding: 8px 0;">{self.user_id.name if self.user_id else 'Unknown'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Submission Date:</td>
                            <td style="padding: 8px 0;">{self.date_created.strftime('%Y-%m-%d %H:%M') if self.date_created else 'N/A'}</td>
                        </tr>
                    </table>
                </div>
                
                {f'<div style="background-color: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0;"><strong>Reason for Change:</strong><br/>{self.reason}</div>' if self.reason else ''}
                
                <p style="margin-top: 20px;">
                    <a href="{self._get_eco_url()}" 
                       style="background-color: #28a745; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Review ECO
                    </a>
                </p>
                
                <p style="color: #6c757d; font-size: 14px; margin-top: 30px;">
                    Please review the proposed changes and approve or reject this ECO at your earliest convenience.
                </p>
            </div>
        </div>
        """
        
        # Send email to all approvers
        for approver in approvers:
            if approver.partner_id and approver.partner_id.email:
                self.message_post(
                    body=email_body,
                    subject=f"ECO {self.name} - Approval Required",
                    partner_ids=[approver.partner_id.id],
                    subtype_xmlid='mail.mt_comment',
                    email_layout_xmlid='mail.mail_notification_light'
                )
    
    def _send_approval_success_notification(self):
        """Send email notification to engineer when ECO is approved and applied"""
        self.ensure_one()
        
        if not self.user_id or not self.user_id.partner_id:
            return  # No engineer to notify
        
        # Determine what was created
        eco_type_label = dict(self._fields['eco_type'].selection).get(self.eco_type)
        target_name = self.product_id.name if self.eco_type == 'product' else self.bom_id.name
        new_version = (self.product_id.version + 1) if self.eco_type == 'product' else (self.bom_id.version + 1)
        
        # Build the email body
        email_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background-color: #28a745; color: white; padding: 20px; border-radius: 5px 5px 0 0;">
                <h2 style="margin: 0;">✅ ECO Approved and Applied</h2>
            </div>
            <div style="background-color: #f8f9fa; padding: 20px; border: 1px solid #dee2e6; border-top: none;">
                <p style="font-size: 16px; margin-top: 0;">Hello {self.user_id.name},</p>
                <p>Great news! Your Engineering Change Order has been approved and successfully applied.</p>
                
                <div style="background-color: white; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold; width: 40%;">ECO Reference:</td>
                            <td style="padding: 8px 0;">{self.name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">ECO Type:</td>
                            <td style="padding: 8px 0;">{eco_type_label}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Target:</td>
                            <td style="padding: 8px 0;">{target_name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Approved By:</td>
                            <td style="padding: 8px 0;">{self.env.user.name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Applied Date:</td>
                            <td style="padding: 8px 0;">{fields.Datetime.now().strftime('%Y-%m-%d %H:%M')}</td>
                        </tr>
                    </table>
                </div>
                
                <div style="background-color: #d1ecf1; padding: 15px; border-left: 4px solid #17a2b8; margin: 20px 0;">
                    <strong>📦 New Version Created:</strong> v{new_version}<br/>
                    <span style="color: #6c757d; font-size: 14px;">The previous version has been archived.</span>
                </div>
                
                <p style="margin-top: 20px;">
                    <a href="{self._get_eco_url()}" 
                       style="background-color: #007bff; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        View ECO Details
                    </a>
                </p>
                
                <p style="color: #6c757d; font-size: 14px; margin-top: 30px;">
                    Your changes are now live in the system. Thank you for your contribution!
                </p>
            </div>
        </div>
        """
        
        # Send email to the engineer
        self.message_post(
            body=email_body,
            subject=f"ECO {self.name} - Approved and Applied ✅",
            partner_ids=[self.user_id.partner_id.id],
            subtype_xmlid='mail.mt_comment',
            email_layout_xmlid='mail.mail_notification_light'
        )
    
    def _send_rejection_notification(self):
        """Send email notification to engineer when ECO is rejected"""
        self.ensure_one()
        
        if not self.user_id or not self.user_id.partner_id:
            return  # No engineer to notify
        
        eco_type_label = dict(self._fields['eco_type'].selection).get(self.eco_type)
        target_name = self.product_id.name if self.eco_type == 'product' else self.bom_id.name
        rejection_reason = self.rejection_reason or 'No specific reason provided.'
        
        # Build the email body
        email_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background-color: #dc3545; color: white; padding: 20px; border-radius: 5px 5px 0 0;">
                <h2 style="margin: 0;">❌ ECO Rejected</h2>
            </div>
            <div style="background-color: #f8f9fa; padding: 20px; border: 1px solid #dee2e6; border-top: none;">
                <p style="font-size: 16px; margin-top: 0;">Hello {self.user_id.name},</p>
                <p>Your Engineering Change Order has been reviewed and rejected by the approver.</p>
                
                <div style="background-color: white; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold; width: 40%;">ECO Reference:</td>
                            <td style="padding: 8px 0;">{self.name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">ECO Type:</td>
                            <td style="padding: 8px 0;">{eco_type_label}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Target:</td>
                            <td style="padding: 8px 0;">{target_name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Rejected By:</td>
                            <td style="padding: 8px 0;">{self.env.user.name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px 0; font-weight: bold;">Rejection Date:</td>
                            <td style="padding: 8px 0;">{fields.Datetime.now().strftime('%Y-%m-%d %H:%M')}</td>
                        </tr>
                    </table>
                </div>
                
                <div style="background-color: #f8d7da; padding: 15px; border-left: 4px solid #dc3545; margin: 20px 0;">
                    <strong>Rejection Reason:</strong><br/>
                    <p style="margin: 10px 0 0 0;">{rejection_reason}</p>
                </div>
                
                <p style="margin-top: 20px;">
                    <a href="{self._get_eco_url()}" 
                       style="background-color: #007bff; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Review and Revise ECO
                    </a>
                </p>
                
                <p style="color: #6c757d; font-size: 14px; margin-top: 30px;">
                    Please review the rejection reason, make the necessary changes, and resubmit your ECO for approval.
                </p>
            </div>
        </div>
        """
        
        # Send email to the engineer
        self.message_post(
            body=email_body,
            subject=f"ECO {self.name} - Rejected ❌",
            partner_ids=[self.user_id.partner_id.id],
            subtype_xmlid='mail.mt_comment',
            email_layout_xmlid='mail.mail_notification_light'
        )
    
    def _get_eco_url(self):
        """Generate URL to view this ECO record"""
        self.ensure_one()
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        return f"{base_url}/web#id={self.id}&model=ecoflow.eco&view_type=form"
