import pandas as pd

# Stage 2: Data Engineer Task
# --------------------------------

# 1. Ingestion
patients_df = pd.read_csv("raw_data/patients_data_with_doctor.csv")
doctors_df = pd.read_csv("raw_data/doctors_info.csv")
feedback_df = pd.read_json("raw_data/patient_feedback.json")

# 2. Cleansing
# Remove currency symbols (if any) and convert cost to float
patients_df['treatment_cost'] = patients_df['treatment_cost'] \
    .replace(r'[\$,]', '', regex=True).astype(float)

# If quantity column is missing, create it as 1
if 'quantity' not in patients_df.columns:
    patients_df['quantity'] = 1

# Standardize date format
patients_df['treatment_date'] = pd.to_datetime(
    patients_df['treatment_date'], format='mixed', errors='coerce'
)
feedback_df['review_date'] = pd.to_datetime(
    feedback_df['review_date'], format='mixed', errors='coerce'
)

# 3. Transformation
patients_df['total_billing'] = patients_df['treatment_cost'] * patients_df['quantity']

# Keep latest feedback per treatment_id + patient_id
feedback_df = feedback_df.sort_values('review_date').drop_duplicates(
    subset=['treatment_id', 'patient_id'], keep='last'
)

# Merge patient treatment data with feedback
merged_df = pd.merge(
    patients_df,
    feedback_df,
    on=['treatment_id', 'patient_id'],
    how='left'
)

# Merge with doctor info
merged_df = pd.merge(
    merged_df,
    doctors_df,
    on='doctor_id',
    how='left'
)

# Keep only rows with positive cost
merged_df = merged_df[merged_df['treatment_cost'] > 0]

# 4. Loading to warehouse
processed_path = "data_warehouse/processed_treatment_data.csv"
merged_df.to_csv(processed_path, index=False)

print(f"Processed data saved to {processed_path}")
