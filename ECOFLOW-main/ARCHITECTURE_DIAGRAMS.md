# EcoFlow - Visual Architecture Diagram

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                      (Member 3 - Frontend)                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ Products │  │   BOMs   │  │   ECOs   │  │ Reports  │      │
│  │  Views   │  │  Views   │  │  Views   │  │  Views   │      │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘      │
│                                                                 │
│  Tree | Form | Search | Kanban | Comparison Views              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                      BUSINESS LOGIC LAYER                       │
│              (Member 1 & 2 - Backend Models)                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────┐  │
│  │  Product Model  │  │    BOM Model    │  │   ECO Model   │  │
│  │  (Member 1)     │  │   (Member 1)    │  │  (Member 2)   │  │
│  ├─────────────────┤  ├─────────────────┤  ├───────────────┤  │
│  │ • Versioning    │  │ • Versioning    │  │ • Workflow    │  │
│  │ • Status        │  │ • Components    │  │ • Approval    │  │
│  │ • Immutability  │  │ • Operations    │  │ • Rejection   │  │
│  │ • Pricing       │  │ • Immutability  │  │ • Versioning  │  │
│  └─────────────────┘  └─────────────────┘  │ • Emails      │  │
│                                             └───────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                    SECURITY & ACCESS CONTROL                    │
│                    (Member 4 - DevOps)                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │Engineer  │  │Approver  │  │Operations│  │  Admin   │      │
│  ├──────────┤  ├──────────┤  ├──────────┤  ├──────────┤      │
│  │Create    │  │Approve   │  │Read Only │  │Full      │      │
│  │Edit      │  │Reject    │  │View All  │  │Access    │      │
│  │Submit    │  │View All  │  │          │  │Manage    │      │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                      DATA PERSISTENCE                           │
│                    (Member 4 - DevOps)                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│              ┌─────────────────────────────┐                   │
│              │   PostgreSQL Database       │                   │
│              │   (Version History Stored)  │                   │
│              └─────────────────────────────┘                   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL INTEGRATIONS                        │
│                      (Member 2 - Backend)                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│              ┌─────────────────────────────┐                   │
│              │   SMTP Email Server         │                   │
│              │   (Notifications)           │                   │
│              └─────────────────────────────┘                   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## ECO Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     ECO WORKFLOW PROCESS                        │
└─────────────────────────────────────────────────────────────────┘

    ENGINEER                    SYSTEM                   APPROVER
       │                          │                          │
       │  1. Create ECO           │                          │
       ├─────────────────────────>│                          │
       │                          │                          │
       │  2. Add Proposed Changes │                          │
       ├─────────────────────────>│                          │
       │                          │                          │
       │  3. Submit for Approval  │                          │
       ├─────────────────────────>│                          │
       │                          │                          │
       │                          │  4. Send Email           │
       │                          ├─────────────────────────>│
       │                          │     📧 Notification      │
       │                          │                          │
       │                          │  5. Review ECO           │
       │                          │<─────────────────────────┤
       │                          │                          │
       │                          │                          │
       │                     ┌────┴────┐                     │
       │                     │ Approve │                     │
       │                     │    or   │                     │
       │                     │ Reject? │                     │
       │                     └────┬────┘                     │
       │                          │                          │
       │          ┌───────────────┴───────────────┐          │
       │          │                               │          │
       │     APPROVED                         REJECTED       │
       │          │                               │          │
       │          │  6a. Create New Version       │          │
       │          │      Archive Old Version      │          │
       │          │      Mark ECO as Done         │          │
       │          │                               │          │
       │          │  7a. Send Success Email       │  6b. Send Rejection Email
       │<─────────┤     📧 Approved!              │<─────────┤     📧 Rejected
       │          │                               │          │
       │          │                               │  7b. Engineer Revises
       │          │                               │<─────────┤
       │          │                               │          │
       │          │                               │  8b. Resubmit
       │          │<──────────────────────────────┤          │
       │          │                               │          │
       ▼          ▼                               ▼          ▼
    DONE      SUCCESS                          REVISED    RETRY
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRODUCT VERSIONING FLOW                      │
└─────────────────────────────────────────────────────────────────┘

Product v1 (Draft)
    │
    │ Engineer edits freely
    │
    ▼
Product v1 (Active) ──────┐
    │                     │
    │ LOCKED             │ ECO Created
    │ Read-Only          │
    │                     ▼
    │              ECO (Proposed Changes)
    │                     │
    │                     │ Approved
    │                     │
    │                     ▼
    ├──────────────> Product v2 (Active)
    │                     │
    ▼                     │
Product v1 (Archived)     │ LOCKED
    │                     │ Read-Only
    │                     │
    │                     ▼
    │              ECO (More Changes)
    │                     │
    │                     │ Approved
    │                     │
    │                     ▼
    ├──────────────> Product v3 (Active)
    │                     │
    ▼                     ▼
Product v2 (Archived)  Current Version
    │
    ▼
 History
```

---

## Security Matrix

```
┌─────────────────────────────────────────────────────────────────┐
│                      PERMISSION MATRIX                          │
└─────────────────────────────────────────────────────────────────┘

                    Engineer  Approver  Operations  Admin
                    ────────  ────────  ──────────  ─────
Products
  Create              ✅        ❌         ❌         ✅
  Read                ✅        ✅         ✅         ✅
  Update              ✅        ❌         ❌         ✅
  Delete              ❌        ❌         ❌         ✅

BOMs
  Create              ✅        ❌         ❌         ✅
  Read                ✅        ✅         ✅         ✅
  Update              ✅        ❌         ❌         ✅
  Delete              ❌        ❌         ❌         ✅

ECOs
  Create              ✅        ❌         ❌         ✅
  Read                ✅        ✅         ✅         ✅
  Update              ✅        ✅*        ❌         ✅
  Delete              ❌        ❌         ❌         ✅
  Approve             ❌        ✅         ❌         ✅
  Reject              ❌        ✅         ❌         ✅

* Approvers can only update for approval/rejection actions
```

---

## Email Notification Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                   EMAIL NOTIFICATION SYSTEM                     │
└─────────────────────────────────────────────────────────────────┘

EVENT: ECO Submitted
    │
    ├─> Get all Approver group users
    │
    ├─> Generate HTML email (Blue theme)
    │   ├─ ECO Reference
    │   ├─ ECO Type
    │   ├─ Target Product/BOM
    │   ├─ Submitted By
    │   ├─ Reason for Change
    │   └─ Direct Link to ECO
    │
    └─> Send to all Approvers 📧


EVENT: ECO Approved
    │
    ├─> Get Engineer (ECO creator)
    │
    ├─> Generate HTML email (Green theme)
    │   ├─ ECO Reference
    │   ├─ Approved By
    │   ├─ New Version Number
    │   ├─ Success Message
    │   └─ Direct Link to ECO
    │
    └─> Send to Engineer 📧


EVENT: ECO Rejected
    │
    ├─> Get Engineer (ECO creator)
    │
    ├─> Generate HTML email (Red theme)
    │   ├─ ECO Reference
    │   ├─ Rejected By
    │   ├─ Rejection Reason
    │   ├─ Revision Instructions
    │   └─ Direct Link to ECO
    │
    └─> Send to Engineer 📧
```

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    DOCKER DEPLOYMENT                            │
└─────────────────────────────────────────────────────────────────┘

                    ┌──────────────────┐
                    │   User Browser   │
                    └────────┬─────────┘
                             │
                             │ HTTP
                             │ Port 8069
                             ▼
                    ┌──────────────────┐
                    │  Docker Network  │
                    └────────┬─────────┘
                             │
            ┌────────────────┴────────────────┐
            │                                 │
            ▼                                 ▼
   ┌────────────────┐              ┌────────────────┐
   │  Odoo Web      │              │  PostgreSQL    │
   │  Container     │◄────────────►│  Container     │
   │  (odoo:17.0)   │   DB Conn    │  (postgres:15) │
   └────────┬───────┘              └────────┬───────┘
            │                                │
            │                                │
            ▼                                ▼
   ┌────────────────┐              ┌────────────────┐
   │  odoo-data     │              │   db-data      │
   │  Volume        │              │   Volume       │
   │  (Persistent)  │              │  (Persistent)  │
   └────────────────┘              └────────────────┘
            │
            │ Mounts
            ▼
   ┌────────────────┐
   │  EcoFlow       │
   │  Module        │
   │  (Local Code)  │
   └────────────────┘
```

---

## Team Collaboration Map

```
┌─────────────────────────────────────────────────────────────────┐
│                    TEAM COLLABORATION                           │
└─────────────────────────────────────────────────────────────────┘

    Member 1              Member 2              Member 3
  (Core Models)        (ECO Workflow)         (Frontend)
       │                    │                      │
       │  Provides          │                      │
       │  Models            │  Uses Models         │
       ├───────────────────>│                      │
       │                    │                      │
       │                    │  Provides            │
       │                    │  Actions             │
       │                    ├─────────────────────>│
       │                    │                      │
       │  Provides          │                      │
       │  Field Defs        │                      │
       ├────────────────────┼─────────────────────>│
       │                    │                      │
       │                    │                      │
       └────────────────────┴──────────────────────┘
                            │
                            │ All use
                            ▼
                      ┌──────────┐
                      │ Member 4 │
                      │ (DevOps) │
                      └──────────┘
                      │          │
              Security│          │Docker
                      │          │
                      ▼          ▼
                  Groups      Deployment
```

---

## Version History Timeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    VERSION TIMELINE                             │
└─────────────────────────────────────────────────────────────────┘

v17.0.1.0.0  ├─ Initial project setup
             │  Basic models created
             │
v17.0.1.1.0  ├─ Product and BOM models complete
             │  Versioning system implemented
             │
v17.0.1.2.0  ├─ ECO workflow added
             │  Approval process implemented
             │
v17.0.1.3.0  ├─ Views and UI complete
             │  Reports added
             │
v17.0.1.4.0  ├─ Security and access control
             │  Docker deployment ready
             │
v17.0.1.5.0  ├─ Email notifications added ⭐ CURRENT
             │  Email configuration menu
             │  Production ready
```

---

*Use these diagrams in your presentation to visualize the system!*
