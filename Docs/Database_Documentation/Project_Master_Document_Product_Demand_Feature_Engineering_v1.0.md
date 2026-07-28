# Project Master Document v1.0

# Product Demand Feature Engineering Platform

## Purpose

This document is the single source of truth for the project. It is
intended for: - Future AI context loading - Python / ML team
onboarding - Developer handoff - Architecture continuity

------------------------------------------------------------------------

# 1. Project Goal

The project creates a deterministic SQL-based feature engineering
platform for product demand forecasting.

The system converts historical product observations into validated
machine-learning-ready features.

SQL owns: - Data preparation - Feature generation - Feature quality
rules - Feature Store population

Python consumes generated features and must not recreate business logic.

------------------------------------------------------------------------

# 2. Current Architecture

Source Sales Data

↓

ML.ProductDateObservation

↓

Feature Engineering Layer

-   Calendar Features
-   Lag Features
-   Rolling Features

↓

Feature Store

↓

Training Dataset

↓

Python ML Pipeline

------------------------------------------------------------------------

# 3. Core Design Principles

## Metadata Driven Design

Feature behavior must come from ML.FeatureCatalog.

Avoid: - Hardcoded feature rules - Hardcoded windows - Duplicated
business logic

------------------------------------------------------------------------

## NULL Handling Decision

Important architectural decision:

NULL is not zero.

No-sales records must remain NULL for rolling calculations.

Reason:

Wrong: AVG(18,0)=9

Correct: AVG(18,NULL)=18

------------------------------------------------------------------------

# 4. Main Database Objects

## ML.ProductDateObservation

Role: Base observation layer.

Grain: ProductID + ProductUnitID + DateKey

Contains: - ObservationVersion - DateKey - HasSalesRecord -
DailyMajorUnitQuantity - DailySalesAmount

------------------------------------------------------------------------

## ML.FeatureCatalog

Role: Feature metadata contract.

Important fields: - FeatureCode - CalculationDefinition -
LookbackWindowDays - NullHandling - SourceObject - SourceColumn

------------------------------------------------------------------------

# 5. Feature Inventory

Lag: - OBS-LAG-001 - OBS-LAG-002 - OBS-LAG-003 - OBS-LAG-007 -
OBS-LAG-014 - OBS-LAG-030

Rolling: - OBS-AVG-007 - OBS-AVG-014 - OBS-AVG-030 - OBS-SUM-007 -
OBS-SUM-014 - OBS-SUM-030 - OBS-MIN-007 - OBS-MIN-014 - OBS-MAX-007 -
OBS-MAX-014 - OBS-STD-007 - OBS-STD-014

------------------------------------------------------------------------

# 6. Validation Framework

Validation compares: - Expected features - Persisted features

Success criteria:

DifferenceCount = 0

IsSemanticallyEquivalent = 1

------------------------------------------------------------------------

# 7. Historical Debug Decisions

## Issue: 5,416,947 Differences

Root cause: No-sales values were converted to zero.

Resolution: Keep NULL values and ignore them during aggregation.

Result: Difference reduced from millions to only precision-level
differences.

------------------------------------------------------------------------

# 8. Current Status

Completed: - Observation Layer - Feature Catalog - Lag Features -
Rolling Feature Logic - Validation Framework - Feature Store Loading

Current: Final validation alignment.

Next: - Training Dataset - Python ML Pipeline - Model Baseline -
Production Monitoring

------------------------------------------------------------------------

# 9. Python Integration Contract

Python receives: - Feature values - Availability flags - Quality status

Python does not: - Calculate SQL features - Change null rules - Redefine
business logic

------------------------------------------------------------------------

# 10. Development Rules

Before any feature change:

1.  Update metadata if required.
2.  Update SQL logic.
3.  Run validation.
4.  Update documentation.

Never: - Hardcode feature behavior - Convert NULL to zero - Bypass
validation
