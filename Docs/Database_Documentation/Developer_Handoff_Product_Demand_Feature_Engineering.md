# Developer Handoff

## Product Demand Feature Engineering

------------------------------------------------------------------------

# Deployment Principles

The SQL feature layer is the source of deterministic feature generation.

Developers must preserve feature contracts.

------------------------------------------------------------------------

# Main Procedures

Important procedures:

-   ML.usp_LoadProductDateObservation
-   ML.usp_LoadProductDateDemandLagFeatures
-   ML.usp_LoadProductDateDemandRollingFeatures
-   ML.usp_ValidateProductDateDemandRollingFeatures
-   ML.usp_BuildTrainingDataset

------------------------------------------------------------------------

# Validation Requirement

Every feature change must pass validation.

Required condition:

DifferenceCount = 0

Semantic equivalence must be true.

------------------------------------------------------------------------

# Known Historical Issue

Problem:

No-sale records were incorrectly converted to zero.

Impact:

Rolling features were mathematically incorrect.

Resolution:

Keep missing source values as NULL.

------------------------------------------------------------------------

# Coding Rules

Forbidden:

-   Feature-specific hardcoding
-   Hidden business rules
-   Python-side recreation of SQL calculations
-   NULL to zero conversion

Required:

-   Metadata driven design
-   Validation after changes
-   Documentation updates

------------------------------------------------------------------------

# Python Team Interface

SQL provides:

-   Feature values
-   Availability flags
-   Quality status

Python provides:

-   Model training
-   Evaluation
-   Experiment management

------------------------------------------------------------------------

# Change Checklist

Before merge:

\[ \] FeatureCatalog updated if required

\[ \] SQL logic documented

\[ \] Validation executed

\[ \] No hardcoded feature assumptions

\[ \] Python compatibility checked
