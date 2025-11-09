# Visual Design Specification: AI Personal Budget Planner

**Version:** 1.0  
**Date:** October 17, 2025  
**Purpose:** Visual design system and UI specifications for frontend implementation

---

## 1. Design Philosophy

### Core Principles
- **Clarity over Cleverness**: Financial data must be immediately understandable
- **Progressive Disclosure**: Show essentials first, details on demand
- **Trust through Transparency**: Always explain AI recommendations
- **Calm Design**: Reduce anxiety around money management
- **Action-Oriented**: Every screen should have a clear next step

### Visual Tone
- **Professional but Approachable**: Not corporate banking, not playful fintech
- **Confident and Reassuring**: "We've got this together"
- **Data-Rich but Digestible**: Numbers matter, but context matters more

---

## 2. Design System

### 2.1 Color Palette

**Primary Colors:**
```css
--primary-600: #059669;      /* Success green - main actions, positive progress */
--primary-500: #10B981;      /* Lighter green - hover states */
--primary-400: #34D399;      /* Accent green */

--secondary-600: #7C3AED;    /* Insights purple - AI recommendations */
--secondary-500: #8B5CF6;    /* Lighter purple - highlights */

--neutral-900: #111827;      /* Headings, primary text */
--neutral-700: #374151;      /* Body text */
--neutral-500: #6B7280;      /* Secondary text */
--neutral-300: #D1D5DB;      /* Borders, dividers */
--neutral-100: #F3F4F6;      /* Background, cards */
--neutral-50: #F9FAFB;       /* Page background */

--white: #FFFFFF;
```

**Status Colors:**
```css
--success: #10B981;          /* On budget, goals met */
--warning: #F59E0B;          /* Close to limit, attention needed */
--danger: #EF4444;           /* Over budget, urgent action */
--info: #3B82F6;             /* Informational, neutral insights */
```

**Semantic Usage:**
- Green: Savings, positive trends, completed goals
- Purple: AI insights, recommendations, smart features
- Red: Overspending, debt, urgent alerts
- Orange: Warnings, approaching limits
- Blue: Informational tips, context

### 2.2 Typography

**Font Stack:**
```css
--font-primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
--font-mono: 'JetBrains Mono', 'Courier New', monospace; /* For currency/numbers */
```

**Type Scale:**
```css
--text-xs: 0.75rem;     /* 12px - labels, captions */
--text-sm: 0.875rem;    /* 14px - body small, secondary text */
--text-base: 1rem;      /* 16px - body text */
--text-lg: 1.125rem;    /* 18px - large body, card titles */
--text-xl: 1.25rem;     /* 20px - section headings */
--text-2xl: 1.5rem;     /* 24px - page headings */
--text-3xl: 1.875rem;   /* 30px - hero numbers */
--text-4xl: 2.25rem;    /* 36px - dashboard totals */
```

**Font Weights:**
```css
--font-normal: 400;
--font-medium: 500;     /* Most UI text */
--font-semibold: 600;   /* Headings, emphasis */
--font-bold: 700;       /* Large numbers, CTAs */
```

### 2.3 Spacing System

**8px Base Grid:**
```css
--space-1: 0.25rem;   /* 4px */
--space-2: 0.5rem;    /* 8px */
--space-3: 0.75rem;   /* 12px */
--space-4: 1rem;      /* 16px - base unit */
--space-6: 1.5rem;    /* 24px */
--space-8: 2rem;      /* 32px */
--space-12: 3rem;     /* 48px */
--space-16: 4rem;     /* 64px */
```

### 2.4 Elevation & Shadows

```css
--shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);              /* Subtle cards */
--shadow-md: 0 4px 6px rgba(0, 0, 0, 0.07);              /* Elevated cards */
--shadow-lg: 0 10px 15px rgba(0, 0, 0, 0.1);             /* Modals, dropdowns */
--shadow-xl: 0 20px 25px rgba(0, 0, 0, 0.15);            /* Important dialogs */
```

### 2.5 Border Radius

```css
--radius-sm: 0.375rem;   /* 6px - buttons, small inputs */
--radius-md: 0.5rem;     /* 8px - cards, default */
--radius-lg: 0.75rem;    /* 12px - large cards */
--radius-xl: 1rem;       /* 16px - modals */
--radius-full: 9999px;   /* Pills, badges */
```

---

## 3. Component Library

### 3.1 Currency Display Component

**Large Currency (Dashboard Totals)**
```
┌─────────────────────────┐
│  Monthly Income         │
│  $5,234.00             │ ← 36px bold, monospace
│  ↑ $200 from last month│ ← 14px, success green
└─────────────────────────┘
```

**Visual Rules:**
- Always show 2 decimal places
- Use comma separators for thousands
- Negative amounts in red with minus sign: -$234.00
- Positive changes with ↑, negative with ↓
- Monospace font for number alignment

### 3.2 Progress Bar Component

**Budget Category Progress**
```
Groceries              $342 / $400 (85%)
████████████████░░░░   [On track badge]
```

**States:**
- 0-75%: Green fill
- 76-90%: Yellow fill, "Approaching limit" badge
- 91-100%: Orange fill, "Almost over" badge
- >100%: Red fill, "Over budget" badge, show overage amount

**Visual Specs:**
```css
height: 8px;
background: var(--neutral-200);
border-radius: var(--radius-full);
transition: width 0.3s ease;
```

### 3.3 Card Component

**Standard Card:**
```
┌────────────────────────────────────┐
│  [Icon]  Card Title          [•••] │ ← 18px semibold
│  ────────────────────────────────  │
│  Card content area                 │
│  • Visual data                     │
│  • Charts or lists                 │
│  • Action buttons                  │
└────────────────────────────────────┘
```

**Specs:**
```css
background: white;
border: 1px solid var(--neutral-200);
border-radius: var(--radius-lg);
padding: var(--space-6);
box-shadow: var(--shadow-sm);
transition: box-shadow 0.2s;

&:hover {
  box-shadow: var(--shadow-md);
}
```

### 3.4 AI Insight Component

**Purple Accent Card for AI Recommendations:**
```
┌────────────────────────────────────────────┐
│  ✨ AI Insight                              │
│  ──────────────────────────────────────    │
│  "Based on your spending patterns, you     │
│   could save an extra $150/month by        │
│   reducing dining out from 15 to 10 times."│
│                                             │
│  [See Details]  [Apply Suggestion]         │
└────────────────────────────────────────────┘
```

**Visual Treatment:**
```css
background: linear-gradient(135deg, #F3F0FF 0%, #E9D5FF 100%);
border-left: 4px solid var(--secondary-600);
```

### 3.5 Button System

**Primary Button (Main Actions):**
```css
background: var(--primary-600);
color: white;
padding: 0.75rem 1.5rem;
border-radius: var(--radius-sm);
font-weight: var(--font-semibold);
transition: all 0.2s;

&:hover {
  background: var(--primary-500);
  transform: translateY(-1px);
}
```

**Secondary Button (Alternative Actions):**
```css
background: transparent;
border: 1px solid var(--neutral-300);
color: var(--neutral-700);
```

**Sizes:**
- Small: `padding: 0.5rem 1rem; font-size: 14px;`
- Medium: `padding: 0.75rem 1.5rem; font-size: 16px;` (default)
- Large: `padding: 1rem 2rem; font-size: 18px;`

### 3.6 Badge Component

**Status Badges:**
```
┌──────────────┐
│ ✓ On Track   │ ← Green
└──────────────┘

┌──────────────┐
│ ⚠ Warning    │ ← Orange
└──────────────┘

┌──────────────┐
│ ✕ Over Budget│ ← Red
└──────────────┘
```

**Specs:**
```css
padding: 0.25rem 0.75rem;
border-radius: var(--radius-full);
font-size: var(--text-xs);
font-weight: var(--font-semibold);
text-transform: uppercase;
letter-spacing: 0.05em;
```

---

## 4. Screen Layouts & User Flows

### 4.1 Onboarding Flow

**Screen 1: Welcome**
```
╔══════════════════════════════════════════════════╗
║                                                  ║
║              💰 Budget Planner                   ║
║                                                  ║
║     Your AI-powered personal budget assistant    ║
║                                                  ║
║          Takes 2 minutes to get started          ║
║                                                  ║
║            [Create Your Budget] ──────►          ║
║                                                  ║
║              Or watch 30s demo video             ║
║                                                  ║
╚══════════════════════════════════════════════════╝
```

**Screen 2: Income Input (Step 1/3)**
```
┌────────────────────────────────────────────────┐
│  Step 1 of 3: Income                   [1][2][3]│
│  ────────────────────────────────────────────  │
│                                                 │
│  What's your monthly take-home income?         │
│  (After taxes and deductions)                  │
│                                                 │
│  ┌──────────────────────┐                      │
│  │  $  5,000            │ ← Large input        │
│  └──────────────────────┘                      │
│                                                 │
│  ☐ I have additional income sources            │
│     (side hustles, freelance, etc.)            │
│                                                 │
│  ────────────────────────────────────────────  │
│  [← Back]                    [Continue →]      │
└────────────────────────────────────────────────┘
```

**Screen 3: Expenses Input (Step 2/3)**
```
┌────────────────────────────────────────────────┐
│  Step 2 of 3: Expenses                [1][2][3]│
│  ────────────────────────────────────────────  │
│                                                 │
│  Tell us about your monthly expenses           │
│                                                 │
│  Fixed Expenses (same every month)             │
│  ┌─────────────────┬──────────┐                │
│  │ Rent/Mortgage   │ $  1,500 │                │
│  │ Utilities       │ $    150 │                │
│  │ Car Payment     │ $    350 │                │
│  │ Insurance       │ $    200 │                │
│  │ [+ Add expense] │          │                │
│  └─────────────────┴──────────┘                │
│                                                 │
│  Variable Expenses (estimates are fine)        │
│  ┌─────────────────┬──────────┐                │
│  │ Groceries       │ $    400 │                │
│  │ Dining Out      │ $    300 │                │
│  │ Gas/Transport   │ $    200 │                │
│  │ Shopping        │ $    200 │                │
│  │ [+ Add expense] │          │                │
│  └─────────────────┴──────────┘                │
│                                                 │
│  💡 Don't worry if estimates aren't perfect    │
│                                                 │
│  ────────────────────────────────────────────  │
│  [← Back]                    [Continue →]      │
└────────────────────────────────────────────────┘
```

**Screen 4: Goals Input (Step 3/3)**
```
┌────────────────────────────────────────────────┐
│  Step 3 of 3: Goals                   [1][2][3]│
│  ────────────────────────────────────────────  │
│                                                 │
│  What are your financial goals? (Pick 1-3)     │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │ 🛡️  Build Emergency Fund                 │  │
│  │    Save 3-6 months of expenses           │  │
│  │    Target: $10,000  Timeline: 12 months  │  │
│  │    [Selected ✓]                          │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │ 💳  Pay Off Debt                         │  │
│  │    Credit card balance: $5,000           │  │
│  │    Interest rate: 18.5%                  │  │
│  │    [Select]                              │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  [+ Add Custom Goal]                           │
│                                                 │
│  ────────────────────────────────────────────  │
│  [← Back]      [Generate My Budget →]         │
└────────────────────────────────────────────────┘
```

**Screen 5: AI Processing (Loading State)**
```
┌────────────────────────────────────────────────┐
│                                                 │
│            🤖 Creating Your Budget...           │
│                                                 │
│       ████████████████░░░░░░░░░░░░░            │
│                                                 │
│  ✓ Analyzing your income and expenses          │
│  ✓ Calculating optimal savings targets         │
│  ⏳ Finding best budget strategies...           │
│  ○ Building your personalized plan             │
│                                                 │
│           Estimated time: 8 seconds             │
│                                                 │
└────────────────────────────────────────────────┘
```

### 4.2 Main Dashboard

**Desktop Layout (1440px wide):**
```
┌─────────────────────────────────────────────────────────────────────────┐
│  Budget Planner         [October 2025 ▼]                    [Profile ⚙] │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │
│  │  Income     │  │  Spent      │  │  Remaining  │  │  Saved      │   │
│  │  $5,234     │  │  $3,542     │  │  $1,192     │  │  $500       │   │
│  │  ↑ 4%      │  │  68% used   │  │  23%        │  │  Goal: 10%  │   │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘   │
│                                                                          │
│  ┌───────────────────────────────────┐  ┌─────────────────────────┐    │
│  │  Spending by Category             │  │  ✨ AI Insights         │    │
│  │  ────────────────────────────────│  │  ─────────────────────  │    │
│  │                                   │  │  You're on track this   │    │
│  │  [Donut Chart]                    │  │  month! 🎉              │    │
│  │                                   │  │                         │    │
│  │  Housing      $1,500  (29%) ■■■  │  │  💡 Consider moving     │    │
│  │  Food         $700   (13%) ■■    │  │  $50 from dining out    │    │
│  │  Transport    $550   (11%) ■■    │  │  to savings to reach    │    │
│  │  Shopping     $350   (7%)  ■     │  │  your goal 2 weeks      │    │
│  │  Other        $442   (8%)  ■     │  │  faster.                │    │
│  │                                   │  │                         │    │
│  │  [See All Categories]             │  │  [Learn More]           │    │
│  └───────────────────────────────────┘  └─────────────────────────┘    │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │  Category Budgets                                     [Add ▼]      │ │
│  │  ───────────────────────────────────────────────────────────────  │ │
│  │                                                                    │ │
│  │  🏠 Housing                    $1,500 / $1,500 (100%)  [On Track] │ │
│  │  ████████████████████░░        Fixed expense                      │ │
│  │                                                                    │ │
│  │  🍕 Dining Out                 $342 / $300 (114%)  [Over Budget]  │ │
│  │  ████████████████████████      $42 over                           │ │
│  │                                                                    │ │
│  │  🛒 Groceries                  $285 / $400 (71%)   [On Track]     │ │
│  │  ██████████████░░░░░░░         $115 remaining                     │ │
│  │                                                                    │ │
│  │  ⛽ Transportation             $180 / $200 (90%)   [Warning]       │ │
│  │  ██████████████████░░          Getting close                      │ │
│  │                                                                    │ │
│  │  [View All 12 Categories]                                         │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                          │
│  ┌───────────────────────────────────┐  ┌─────────────────────────┐    │
│  │  Goals Progress                   │  │  Recent Transactions    │    │
│  │  ────────────────────────────────│  │  ─────────────────────  │    │
│  │                                   │  │  Today                  │    │
│  │  🛡️  Emergency Fund              │  │  Starbucks      -$5.50  │    │
│  │  $3,500 / $10,000 (35%)          │  │  Shell Gas     -$45.00  │    │
│  │  ████████░░░░░░░░░░░░░░░░        │  │                         │    │
│  │  8 months remaining              │  │  Yesterday              │    │
│  │                                   │  │  Trader Joe's -$87.23   │    │
│  │  💳 Pay Off Credit Card          │  │  Netflix       -$15.99  │    │
│  │  $3,200 / $5,000 (64%)           │  │                         │    │
│  │  ████████████████░░░░░░░░        │  │  [View All]             │    │
│  │  6 months remaining              │  │                         │    │
│  │                                   │  └─────────────────────────┘    │
│  │  [View All Goals]                 │                                 │
│  └───────────────────────────────────┘                                 │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

**Mobile Layout (375px wide):**
```
┌─────────────────────────────┐
│  ☰  October 2025        [⚙] │
├─────────────────────────────┤
│  Monthly Overview           │
│  ─────────────────────      │
│  Income        $5,234 ↑     │
│  Spent         $3,542 (68%) │
│  Remaining     $1,192       │
│  ═══════════════════════    │
│                             │
│  [Donut Chart]              │
│  Your spending breakdown    │
│  ═══════════════════════    │
│                             │
│  ✨ AI Insight              │
│  ─────────────────────      │
│  You're on track! 🎉        │
│  Consider moving $50 from   │
│  dining to savings.         │
│  [Learn More]               │
│  ═══════════════════════    │
│                             │
│  Top Categories             │
│  ─────────────────────      │
│  🍕 Dining Out              │
│  $342 / $300 (114%)         │
│  ████████████████████       │
│  ⚠ Over by $42              │
│  ─────────────────────      │
│  🛒 Groceries               │
│  $285 / $400 (71%)          │
│  ██████████████░░░          │
│  ✓ $115 remaining           │
│  ─────────────────────      │
│  [View All Categories]      │
│                             │
└─────────────────────────────┘
```

### 4.3 Category Detail View

```
┌─────────────────────────────────────────────────────────────────┐
│  [← Back]   Dining Out                            [Edit Budget] │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Budget Status                                           │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │         $342 of $300 spent (114%)                        │   │
│  │         $42 over budget                                  │   │
│  │         ████████████████████████ [Over Budget]           │   │
│  │                                                           │   │
│  │         17 days remaining in October                     │   │
│  │                                                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  ✨ AI Recommendations                                   │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  You've dined out 15 times this month (avg $23/meal).    │   │
│  │                                                           │   │
│  │  💡 Tips to get back on track:                           │   │
│  │  • Limit to 10 restaurant visits/month                   │   │
│  │  • Try meal prepping on Sundays                          │   │
│  │  • Set up spending alerts at $250                        │   │
│  │                                                           │   │
│  │  [Set Alert]  [Adjust Budget]                            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Spending Trend                                          │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  [Line Chart]                                            │   │
│  │  June: $275  July: $310  Aug: $295  Sep: $320  Oct: $342│   │
│  │  Trending up 7% over 5 months                            │   │
│  │                                                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Recent Transactions                     [View All (43)] │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  Oct 17  Chipotle              $15.50  [Dining Out]      │   │
│  │  Oct 15  Local Bistro          $67.00  [Dining Out]      │   │
│  │  Oct 14  Starbucks              $5.50  [Dining Out]      │   │
│  │  Oct 12  Thai Restaurant       $45.00  [Dining Out]      │   │
│  │  Oct 10  Door Dash             $32.00  [Dining Out]      │   │
│  │                                                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 4.4 Goals Dashboard

```
┌─────────────────────────────────────────────────────────────────┐
│  [← Dashboard]   Financial Goals                  [+ Add Goal]  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Overall Progress                                        │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  2 of 3 goals on track                                   │   │
│  │  Combined progress: 48%                                  │   │
│  │                                                           │   │
│  │  [Circle Progress Chart]                                 │   │
│  │                                                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  🛡️  Emergency Fund                        [Priority: 1] │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  $3,500 saved of $10,000 goal (35%)                      │   │
│  │  ████████░░░░░░░░░░░░░░░░                                │   │
│  │                                                           │   │
│  │  📊 Progress:                                            │   │
│  │  • Contributing $500/month                               │   │
│  │  • 8 months remaining (Target: June 2026)                │   │
│  │  • On track to finish early! 🎉                          │   │
│  │                                                           │   │
│  │  💡 AI Insight: Your current pace puts you 2 weeks       │   │
│  │  ahead of schedule. Consider increasing to $550/month    │   │
│  │  to finish by May.                                       │   │
│  │                                                           │   │
│  │  [Adjust Contribution]  [View History]                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  💳  Pay Off Credit Card                   [Priority: 2] │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  $3,200 remaining of $5,000 debt (64% paid)              │   │
│  │  ████████████████░░░░░░░░                                │   │
│  │                                                           │   │
│  │  📊 Status:                                              │   │
│  │  • Paying $300/month ($150 min + $150 extra)             │   │
│  │  • 11 months remaining                                   │   │
│  │  • Saving $423 in interest 💰                            │   │
│  │                                                           │   │
│  │  💡 Debt Strategy: Avalanche Method                      │   │
│  │  Targeting highest interest rate first (18.5% APR)       │   │
│  │                                                           │   │
│  │  ⚠️ Behind by $150: Missed extra payment last month      │   │
│  │                                                           │   │
│  │  [Make Payment]  [Adjust Strategy]                       │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 4.5 AI Insights Page

```
┌─────────────────────────────────────────────────────────────────┐
│  [← Dashboard]   AI Insights                                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Your personalized financial analysis                           │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  ✨ Top Recommendations                                  │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  1. Reduce Dining Out by 30% → Save $90/month            │   │
│  │     Impact: Reach emergency fund 1 month faster          │   │
│  │     [Apply This]  [Tell Me More]                         │   │
│  │  ────────────────────────────────────────────────        │   │
│  │  2. Move to 60/20/20 Budget Split                        │   │
│  │     Your spending fits this better than 50/30/20         │   │
│  │     [Show Comparison]  [Switch Framework]                │   │
│  │  ────────────────────────────────────────────────        │   │
│  │  3. Set Up Automatic Savings on Payday                   │   │
│  │     "Pay yourself first" increases success rate 40%      │   │
│  │     [Learn How]  [Remind Me]                             │   │
│  │                                                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  📈 Spending Patterns Detected                           │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  Weekend Spending Surge                                  │   │
│  │  You spend 60% of your dining budget on Fri-Sun          │   │
│  │  [Line Chart showing daily spending]                     │   │
│  │  💡 Try: Set weekend spending limit of $75               │   │
│  │                                                           │   │
│  │  ────────────────────────────────────────────────        │   │
│  │                                                           │   │
│  │  Subscription Creep                                      │   │
│  │  +$45/month in subscriptions over last 6 months          │   │
│  │  Netflix, Spotify, Gym, Audible, NYT, Medium Premium     │   │
│  │  💡 Audit tip: Cancel 2 least-used → Save $25/month      │   │
│  │                                                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  🎯 Optimization Opportunities                           │   │
│  │  ──────────────────────────────────────────────────────  │   │
│  │                                                           │   │
│  │  • Reallocate $100 from shopping to savings              │   │
│  │    Impact: +$1,200/year toward goals                     │   │
│  │                                                           │   │
│  │  • Switch to 50/20/30 split (more aggressive savings)    │   │
│  │    Impact: Emergency fund done 3 months faster           │   │
│  │                                                           │   │
│  │  • Increase debt payments by $50/month                   │   │
│  │    Impact: Save $127 in interest, debt-free 2mo sooner   │   │
│  │                                                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Data Visualizations

### 5.1 Donut Chart (Spending by Category)

**Purpose:** Show category breakdown at a glance  
**Location:** Dashboard top section

**Visual Specs:**
```javascript
{
  type: 'doughnut',
  radius: '70%',
  innerRadius: '50%',
  colors: [
    '#059669', // Housing (green)
    '#10B981', // Food
    '#34D399', // Transport
    '#6EE7B7', // Entertainment
    '#A7F3D0', // Shopping
    '#D1FAE5'  // Other
  ],
  labels: {
    show: true,
    position: 'outside',
    format: '{category}: {percentage}%'
  }
}
```

**Interaction:**
- Hover: Highlight segment, show exact amount
- Click: Navigate to category detail page

### 5.2 Progress Bars (Budget & Goals)

**Variants:**

**Linear Progress (Category Budgets):**
```
Housing    $1,500 / $1,500 (100%)
████████████████████░░  [On Track]
```

**Circular Progress (Goal Achievement):**
```
    ╱────────╲
   ╱  35%     ╲      Emergency Fund
  │            │     $3,500 / $10,000
   ╲  $3,500  ╱      8 months left
    ╲────────╱
```

### 5.3 Trend Line Chart (Spending Over Time)

**Purpose:** Show spending trends across months  
**Location:** Category detail pages

**Visual Specs:**
```javascript
{
  type: 'line',
  xAxis: ['Jun', 'Jul', 'Aug', 'Sep', 'Oct'],
  yAxis: { format: '$0,0' },
  lines: [
    {
      data: [275, 310, 295, 320, 342],
      color: '#7C3AED',
      label: 'Actual Spending'
    },
    {
      data: [300, 300, 300, 300, 300],
      color: '#D1D5DB',
      label: 'Budget',
      style: 'dashed'
    }
  ],
  annotations: {
    goal: { value: 300, label: 'Target', color: '#059669' }
  }
}
```

### 5.4 Stacked Bar Chart (Budget Comparison)

**Purpose:** Compare different budget frameworks  
**Location:** Strategy adjustment modal

```
Current (50/30/20)     Recommended (60/20/20)
┌────┬──┬──┐          ┌──────┬──┬──┐
│Need│Wa│Sa│          │Needs │Wa│Sa│
└────┴──┴──┘          └──────┴──┴──┘
$2,600 1,560 1,040    $3,120  1,040 1,040

                       +$520 needs, +$0 savings
```

---

## 6. Interactive States & Animations

### 6.1 Loading States

**Initial Budget Generation:**
```
Step 1: Show agent execution (with checkmarks appearing)
Step 2: Animated progress bar with % completion
Step 3: Fade in dashboard sections sequentially
```

**Category Updates:**
```
Skeleton loading → Fade in real data
Progress bars animate from 0 to actual value (300ms ease-out)
```

### 6.2 Micro-interactions

**Button Clicks:**
```css
transform: translateY(-2px);
box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
transition: all 0.15s ease-out;
```

**Card Hovers:**
```css
transform: translateY(-2px);
box-shadow: var(--shadow-lg);
border-color: var(--primary-400);
```

**Number Changes:**
```javascript
// Animate numbers counting up
animateValue(start, end, duration) {
  // e.g., $0 → $3,542 over 500ms
}
```

**Success Feedback:**
```
✓ Budget updated!  ← Green checkmark fades in
  Toast notification slides from top
  Auto-dismiss after 3 seconds
```

### 6.3 Error States

**Form Validation:**
```
┌────────────────────┐
│ Monthly Income     │
│ $ abc              │ ← Red border
│ ⚠ Please enter a valid number
└────────────────────┘
```

**Empty States:**
```
┌─────────────────────────────┐
│  📊 No transactions yet     │
│                             │
│  Connect your bank or add   │
│  transactions manually      │
│                             │
│  [Get Started]              │
└─────────────────────────────┘
```

---

## 7. Responsive Breakpoints

```css
/* Mobile First */
--breakpoint-sm: 640px;   /* Large phones */
--breakpoint-md: 768px;   /* Tablets */
--breakpoint-lg: 1024px;  /* Laptops */
--breakpoint-xl: 1280px;  /* Desktops */
--breakpoint-2xl: 1536px; /* Large screens */
```

**Layout Adjustments:**

| Screen Size | Layout |
|------------|---------|
| < 640px | Single column, stacked cards, bottom nav |
| 640-1024px | 2-column grid, side navigation |
| > 1024px | 3-column grid, full dashboard view |

---

## 8. Accessibility Requirements

### 8.1 Color Contrast
- All text must meet WCAG AA standards (4.5:1 ratio minimum)
- Interactive elements: 3:1 ratio minimum
- Don't rely on color alone (use icons + text)

### 8.2 Keyboard Navigation
- All interactive elements focusable via Tab
- Focus indicators: 2px outline with `--primary-600`
- Skip navigation link for screen readers

### 8.3 Screen Reader Support
```html
<!-- Currency -->
<span aria-label="Three thousand five hundred dollars">$3,500</span>

<!-- Progress -->
<div role="progressbar" aria-valuenow="35" aria-valuemin="0" aria-valuemax="100">
  35% complete
</div>

<!-- Status badges -->
<span role="status" aria-live="polite">On track</span>
```

### 8.4 Form Labels
```html
<label for="monthly-income">Monthly Income</label>
<input id="monthly-income" type="number" aria-required="true" />
```

---

## 9. Implementation Guidelines

### 9.1 Recommended Tech Stack

**Frontend Framework:**
- React 18+ with TypeScript
- Tailwind CSS for styling (matches design system)
- Recharts or Chart.js for visualizations
- Framer Motion for animations

**Component Library Foundation:**
- Headless UI for accessible primitives
- Radix UI for complex interactions
- Custom components for domain-specific needs

### 9.2 Component Architecture

```
components/
├── ui/                      # Base components
│   ├── Button.tsx
│   ├── Card.tsx
│   ├── Badge.tsx
│   ├── ProgressBar.tsx
│   └── CurrencyDisplay.tsx
├── budget/                  # Domain components
│   ├── CategoryCard.tsx
│   ├── BudgetProgress.tsx
│   ├── SpendingChart.tsx
│   └── GoalTracker.tsx
├── insights/
│   ├── AIInsightCard.tsx
│   └── RecommendationList.tsx
└── layouts/
    ├── DashboardLayout.tsx
    └── OnboardingLayout.tsx
```

### 9.3 Design Tokens (Tailwind Config)

```javascript
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: {
          400: '#34D399',
          500: '#10B981',
          600: '#059669'
        },
        secondary: {
          500: '#8B5CF6',
          600: '#7C3AED'
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui'],
        mono: ['JetBrains Mono', 'monospace']
      }
    }
  }
}
```

---

## 10. Future Enhancements

### Phase 2 Visual Features
- **Dark Mode**: Complete dark theme with adjusted colors
- **Customizable Dashboard**: Drag-and-drop widget arrangement
- **Advanced Charts**: Sankey diagrams for money flow, heatmaps
- **Mobile App**: Native iOS/Android with biometric login
- **Gamification**: Badges, streaks, achievement animations
- **Comparison Views**: Budget vs. actual side-by-side
- **Export Visuals**: Download charts as images/PDFs

---

## Appendix A: Color Usage Guide

| Color | Use Cases | Don't Use For |
|-------|-----------|---------------|
| Green (#059669) | Savings, positive trends, success states | Errors, warnings, debt |
| Red (#EF4444) | Overspending, debt, urgent alerts | Savings, success states |
| Purple (#7C3AED) | AI insights, premium features | Status indicators |
| Orange (#F59E0B) | Warnings, approaching limits | Success, errors |
| Blue (#3B82F6) | Informational, links | Budget status |

---

## Appendix B: Example Component Code

**CurrencyDisplay.tsx:**
```typescript
interface CurrencyDisplayProps {
  amount: number;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showChange?: { value: number; period: string };
  color?: 'default' | 'success' | 'danger';
}

export function CurrencyDisplay({ 
  amount, 
  size = 'md', 
  showChange,
  color = 'default' 
}: CurrencyDisplayProps) {
  const sizeClasses = {
    sm: 'text-lg',
    md: 'text-2xl',
    lg: 'text-3xl',
    xl: 'text-4xl'
  };
  
  const colorClasses = {
    default: 'text-neutral-900',
    success: 'text-primary-600',
    danger: 'text-red-600'
  };

  return (
    <div className="space-y-1">
      <div className={`font-bold font-mono ${sizeClasses[size]} ${colorClasses[color]}`}>
        {new Intl.NumberFormat('en-US', {
          style: 'currency',
          currency: 'USD'
        }).format(amount)}
      </div>
      
      {showChange && (
        <div className={`text-sm ${showChange.value >= 0 ? 'text-green-600' : 'text-red-600'}`}>
          {showChange.value >= 0 ? '↑' : '↓'} 
          ${Math.abs(showChange.value)} {showChange.period}
        </div>
      )}
    </div>
  );
}
```

---

**END OF VISUAL DESIGN SPECIFICATION**


