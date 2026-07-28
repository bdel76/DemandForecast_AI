# Project Documentation

## Product Demand Feature Engineering Platform

Version: Current Development Snapshot\
Purpose: Technical handoff, Python/ML integration, and future
development reference.

------------------------------------------------------------------------

# 1. Project Objective

The project builds a deterministic ML feature engineering layer for
product demand forecasting.

The objective is to transform historical product sales observations into
validated machine-learning-ready features.

The SQL layer is responsible for: - Data preparation - Feature
generation - Feature quality control - Feature store population

Python/ML layers consume generated features and should not recreate
business logic.

------------------------------------------------------------------------

# 2. High Level Architecture

Source Sales Data

↓

ML.ProductDateObservation

↓

Feature Engineering Layer

-   Lag Features
-   Rolling Features
-   Calendar Features

↓

Feature Store

↓

Training Dataset

↓

Python ML Pipeline

------------------------------------------------------------------------

# 3. Core Database Components

## ML.ProductDateObservation

Purpose: Stores daily product observations.

Grain:

ProductID + ProductUnitID + DateKey

Important attributes: - ObservationVersion - DateKey - HasSalesRecord -
DailyMajorUnitQuantity - DailySalesAmount

------------------------------------------------------------------------

## ML.FeatureCatalog

Metadata-driven feature definition table.

Important columns:

-   FeatureCode
-   CalculationDefinition
-   LookbackWindowDays
-   NullHandling
-   SourceObject
-   SourceColumn

Feature behavior must be driven from metadata.

------------------------------------------------------------------------

# 4. Implemented Features

## Lag Features

Implemented:

-   OBS-LAG-001
-   OBS-LAG-002
-   OBS-LAG-003
-   OBS-LAG-007
-   OBS-LAG-014
-   OBS-LAG-030

Definition:

Target value at D-N.

------------------------------------------------------------------------

## Rolling Features

Implemented:

Average: - OBS-AVG-007 - OBS-AVG-014 - OBS-AVG-030

Sum: - OBS-SUM-007 - OBS-SUM-014 - OBS-SUM-030

Minimum: - OBS-MIN-007 - OBS-MIN-014

Maximum: - OBS-MAX-007 - OBS-MAX-014

Standard Deviation: - OBS-STD-007 - OBS-STD-014

------------------------------------------------------------------------

# 5. Feature Contract

Rolling calculations follow these rules:

-   Window is based on calendar dates.
-   NULL source values are ignored during aggregation.
-   NULL values must never be converted to zero.
-   Aggregate functions must behave consistently with validation logic.

------------------------------------------------------------------------

# 6. Major Issue Found

Initial validation difference:

5,416,947 records.

Root cause:

No-sales observations were converted from NULL to zero.

Incorrect behavior:

AVG(18,0)=9

Expected behavior:

AVG(18,NULL)=18

------------------------------------------------------------------------

# 7. Final Correction

Changed source handling:

Before:

HasSalesRecord = 0 -\> 0

After:

HasSalesRecord = 0 -\> NULL

Result:

Validation difference reduced:

5,416,947 ↓ 4 ↓ 2

Remaining differences are only STDEV precision alignment.

------------------------------------------------------------------------

# 8. Current Status

Completed:

-   Observation layer
-   Feature metadata
-   Lag features
-   Rolling feature logic
-   Validation framework
-   Feature store loading

Current focus:

Final STDEV precision validation.

------------------------------------------------------------------------

# 9. Python Integration Contract

Python should consume Feature Store output.

Python should not: - Recalculate SQL features - Apply business rules -
Modify NULL handling

Recommended flow:

SQL Feature Store → pandas DataFrame → Feature Selection → Model
Training

------------------------------------------------------------------------

# 10. Development Rules

Do not: - Hardcode Feature Codes - Hardcode Lookback Windows - Convert
NULL to zero - Duplicate SQL business logic in Python

Use FeatureCatalog as the source of truth.

------------------------------------------------------------------------

# 11. Roadmap

Phase 1: Finalize validation.

Phase 2: Build and validate training dataset.

Phase 3: Python ML pipeline.

Phase 4: Production scheduling and monitoring.

------------------------------------------------------------------------

# 12. Project Completion Estimate

Data Foundation: 95%

Feature Engineering: 95%

Validation: 95%

Training Dataset: 70%

Python ML Layer: 0-10%

Productionization: 0%

Overall estimated completion: 60-65%
