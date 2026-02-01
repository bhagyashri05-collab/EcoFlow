# EcoFlow Module

## Description
Custom Odoo module for EcoFlow business processes with Engineering Change Order (ECO) workflow.

This module implements a robust versioning and change management system for products and Bills of Materials (BOMs), ensuring data immutability and controlled change processes.

## Version
17.0.1.0.0

## Features

### Core Models
- **ecoflow.product**: Product master data with versioning
- **ecoflow.bom**: Bill of Materials with versioning
- **ecoflow.bom.line**: BOM component lines
- **ecoflow.bom.operation**: BOM manufacturing operations
- **ecoflow.eco**: Engineering Change Orders

### Business Logic
- ✅ **Immutability**: Active and archived products/BOMs are read-only
- ✅ **Versioning**: Automatic version increment on changes
- ✅ **ECO Workflow**: Controlled approval process (New → Approval → Done)
- ✅ **Safety**: Draft ECOs don't affect active master data
- ✅ **Audit Trail**: Full chatter integration

### User Interface
- ✅ **Professional Views**: Clean, minimal Odoo-standard UI
- ✅ **Workflow Buttons**: Context-sensitive actions in headers
- ✅ **Status Badges**: Color-coded status indicators
- ✅ **Comparison View**: Before/after change visualization
- ✅ **JSON Editor**: ACE editor for proposed changes
- ✅ **Kanban Board**: Visual ECO workflow management

For detailed documentation:
- Business Logic: [BUSINESS_LOGIC.md](BUSINESS_LOGIC.md)
- Views: [VIEWS_DOCUMENTATION.md](VIEWS_DOCUMENTATION.md)
- Quick Reference: [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

## Installation
1. Copy this module to your Odoo addons directory
2. Update the apps list: `Settings > Apps > Update Apps List`
3. Search for "EcoFlow" and click Install

## Module Structure
```
ecoflow/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── ecoflow_product.py
│   ├── ecoflow_bom.py
│   └── ecoflow_eco.py
├── views/
│   ├── ecoflow_product_views.xml
│   ├── ecoflow_bom_views.xml
│   ├── ecoflow_eco_views.xml
│   └── ecoflow_menus.xml
├── security/
│   └── ir.model.access.csv
├── data/
│   └── ir_sequence_data.xml
├── README.md
├── BUSINESS_LOGIC.md
├── VIEWS_DOCUMENTATION.md
├── VIEWS_SUMMARY.md
├── QUICK_REFERENCE.md
├── IMPLEMENTATION_SUMMARY.md
└── CHECKLIST.md
```

## Dependencies
- base
- mail
- mrp

## Menu Structure
```
EcoFlow
├── Master Data
│   ├── Products
│   └── Bills of Materials
├── ECO
│   └── Engineering Change Orders
├── Reports
└── Configuration
```

## Statistics
- **Total Files**: 20
- **Total Size**: ~91 KB
- **Models**: 5
- **Views**: 10
- **Documentation Files**: 6

## Author
Your Company

## License
LGPL-3
