# PROJECT QUICK CONTEXT

Project: Product Demand Feature Engineering Platform

Goal: Build a SQL feature engineering layer for demand forecasting.

Architecture: Sales Data -\> ProductDateObservation -\> Features -\>
Feature Store -\> Python ML

Important Rule: NULL is not zero.

Rolling Features: AVG/SUM/MIN/MAX/STDEV use calendar windows and ignore
NULL source values.

Main Metadata: ML.FeatureCatalog

Main Procedures: - ML.usp_LoadProductDateObservation -
ML.usp_LoadProductDateDemandLagFeatures -
ML.usp_LoadProductDateDemandRollingFeatures -
ML.usp_ValidateProductDateDemandRollingFeatures -
ML.usp_BuildTrainingDataset

Current Status: Feature Engineering almost complete. Final validation
phase.

Developer Rule: Do not hardcode features or recreate SQL logic in
Python.
