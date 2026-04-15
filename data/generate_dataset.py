"""
Synthetic Dataset Generator
Generates realistic school dropout data for Indian states (2015-2023)
mimicking UDISE+ structure.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
    "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
    "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Delhi", "Jammu & Kashmir"
]

DISTRICTS_PER_STATE = {
    "Uttar Pradesh": ["Lucknow", "Agra", "Kanpur", "Varanasi", "Allahabad"],
    "Bihar": ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur", "Darbhanga"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Jabalpur", "Gwalior", "Rewa"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad"],
    "West Bengal": ["Kolkata", "Howrah", "Darjeeling", "Murshidabad", "Medinipur"],
    "Odisha": ["Bhubaneswar", "Cuttack", "Sambalpur", "Berhampur", "Rourkela"],
    "Jharkhand": ["Ranchi", "Jamshedpur", "Dhanbad", "Bokaro", "Deoghar"],
    "Assam": ["Guwahati", "Dibrugarh", "Jorhat", "Silchar", "Tezpur"],
    "Chhattisgarh": ["Raipur", "Bilaspur", "Durg", "Korba", "Jagdalpur"],
    "Andhra Pradesh": ["Visakhapatnam", "Vijayawada", "Guntur", "Tirupati", "Kurnool"],
    "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar", "Khammam"],
    "Karnataka": ["Bengaluru", "Mysuru", "Hubli", "Mangaluru", "Belagavi"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhavnagar"],
    "Haryana": ["Gurugram", "Faridabad", "Ambala", "Hisar", "Karnal"],
    "Punjab": ["Amritsar", "Ludhiana", "Jalandhar", "Patiala", "Bathinda"],
    "Kerala": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur", "Kollam"],
    "Himachal Pradesh": ["Shimla", "Kangra", "Mandi", "Solan", "Kullu"],
    "Uttarakhand": ["Dehradun", "Haridwar", "Nainital", "Almora", "Tehri"],
    "Goa": ["Panaji", "Margao", "Vasco", "Mapusa", "Ponda"],
    "Manipur": ["Imphal", "Thoubal", "Bishnupur", "Churachandpur", "Senapati"],
    "Meghalaya": ["Shillong", "Tura", "Jowai", "Nongpoh", "Cherrapunji"],
    "Mizoram": ["Aizawl", "Lunglei", "Champhai", "Kolasib", "Serchhip"],
    "Nagaland": ["Kohima", "Dimapur", "Mokokchung", "Tuensang", "Wokha"],
    "Arunachal Pradesh": ["Itanagar", "Naharlagun", "Pasighat", "Tawang", "Ziro"],
    "Tripura": ["Agartala", "Dharmanagar", "Udaipur", "Kailashahar", "Belonia"],
    "Sikkim": ["Gangtok", "Namchi", "Gyalshing", "Mangan", "Jorethang"],
    "Delhi": ["New Delhi", "East Delhi", "West Delhi", "North Delhi", "South Delhi"],
    "Jammu & Kashmir": ["Srinagar", "Jammu", "Anantnag", "Baramulla", "Pulwama"],
}

EDUCATION_LEVELS = ["Primary", "Upper Primary", "Secondary", "Higher Secondary"]

# State-level base characteristics (higher poverty = higher dropout)
STATE_PROFILE = {
    "Bihar": {"poverty": 0.85, "urban_ratio": 0.12, "literacy": 0.617},
    "Jharkhand": {"poverty": 0.78, "urban_ratio": 0.24, "literacy": 0.666},
    "Rajasthan": {"poverty": 0.70, "urban_ratio": 0.25, "literacy": 0.663},
    "Uttar Pradesh": {"poverty": 0.72, "urban_ratio": 0.22, "literacy": 0.674},
    "Madhya Pradesh": {"poverty": 0.75, "urban_ratio": 0.28, "literacy": 0.699},
    "Odisha": {"poverty": 0.73, "urban_ratio": 0.17, "literacy": 0.728},
    "Chhattisgarh": {"poverty": 0.77, "urban_ratio": 0.23, "literacy": 0.711},
    "Assam": {"poverty": 0.68, "urban_ratio": 0.14, "literacy": 0.728},
    "West Bengal": {"poverty": 0.62, "urban_ratio": 0.32, "literacy": 0.766},
    "Arunachal Pradesh": {"poverty": 0.65, "urban_ratio": 0.23, "literacy": 0.659},
    "Meghalaya": {"poverty": 0.63, "urban_ratio": 0.20, "literacy": 0.748},
    "Manipur": {"poverty": 0.60, "urban_ratio": 0.30, "literacy": 0.796},
    "Nagaland": {"poverty": 0.58, "urban_ratio": 0.29, "literacy": 0.800},
    "Tripura": {"poverty": 0.55, "urban_ratio": 0.26, "literacy": 0.874},
    "Andhra Pradesh": {"poverty": 0.52, "urban_ratio": 0.30, "literacy": 0.672},
    "Telangana": {"poverty": 0.48, "urban_ratio": 0.39, "literacy": 0.663},
    "Maharashtra": {"poverty": 0.45, "urban_ratio": 0.45, "literacy": 0.824},
    "Gujarat": {"poverty": 0.40, "urban_ratio": 0.43, "literacy": 0.782},
    "Karnataka": {"poverty": 0.42, "urban_ratio": 0.38, "literacy": 0.756},
    "Haryana": {"poverty": 0.38, "urban_ratio": 0.35, "literacy": 0.756},
    "Punjab": {"poverty": 0.35, "urban_ratio": 0.37, "literacy": 0.775},
    "Tamil Nadu": {"poverty": 0.32, "urban_ratio": 0.48, "literacy": 0.804},
    "Himachal Pradesh": {"poverty": 0.30, "urban_ratio": 0.10, "literacy": 0.826},
    "Uttarakhand": {"poverty": 0.33, "urban_ratio": 0.31, "literacy": 0.794},
    "Kerala": {"poverty": 0.20, "urban_ratio": 0.47, "literacy": 0.944},
    "Goa": {"poverty": 0.18, "urban_ratio": 0.62, "literacy": 0.882},
    "Sikkim": {"poverty": 0.25, "urban_ratio": 0.25, "literacy": 0.820},
    "Mizoram": {"poverty": 0.28, "urban_ratio": 0.52, "literacy": 0.914},
    "Delhi": {"poverty": 0.22, "urban_ratio": 0.98, "literacy": 0.862},
    "Jammu & Kashmir": {"poverty": 0.50, "urban_ratio": 0.28, "literacy": 0.677},
}

LEVEL_BASE_DROPOUT = {
    "Primary": (5.0, 2.5),
    "Upper Primary": (8.5, 3.5),
    "Secondary": (17.0, 5.0),
    "Higher Secondary": (22.0, 6.0),
}

records = []

for state in STATES:
    profile = STATE_PROFILE.get(state, {"poverty": 0.50, "urban_ratio": 0.30, "literacy": 0.700})
    poverty = profile["poverty"]
    literacy = profile["literacy"]
    districts = DISTRICTS_PER_STATE.get(state, [f"{state} Central", f"{state} North", f"{state} South"])

    for district in districts:
        is_rural = np.random.random() > profile["urban_ratio"]
        urban_rural = "Rural" if is_rural else "Urban"
        rural_factor = 1.25 if is_rural else 0.85

        for year in range(2015, 2024):
            year_factor = 1 - (year - 2015) * 0.025  # improving trend over years

            for level in EDUCATION_LEVELS:
                base_mu, base_sigma = LEVEL_BASE_DROPOUT[level]

                # Compute dropout rates with realistic correlations
                base_dropout = base_mu * (1 + poverty * 0.8) * rural_factor * year_factor
                base_dropout = max(0.5, min(base_dropout, 60.0))

                girl_extra = np.random.uniform(1.2, 3.5) * poverty  # girls have higher dropout in poor areas
                dropout_boys = base_dropout + np.random.normal(0, base_sigma * 0.5)
                dropout_girls = base_dropout + girl_extra + np.random.normal(0, base_sigma * 0.5)
                dropout_boys = max(0.5, min(dropout_boys, 65.0))
                dropout_girls = max(0.5, min(dropout_girls, 65.0))
                dropout_total = (dropout_boys + dropout_girls) / 2

                # Infrastructure scores (negatively correlated with dropout)
                toilet_pct = min(100, max(20, (1 - poverty) * 85 + np.random.normal(0, 8)))
                electricity_pct = min(100, max(30, (1 - poverty) * 88 + np.random.normal(0, 7)))
                water_pct = min(100, max(25, (1 - poverty) * 82 + np.random.normal(0, 9)))

                # Improve infrastructure by year
                infra_year_bonus = (year - 2015) * 1.5
                toilet_pct = min(100, toilet_pct + infra_year_bonus)
                electricity_pct = min(100, electricity_pct + infra_year_bonus)
                water_pct = min(100, water_pct + infra_year_bonus)

                enrollment = int(np.random.uniform(800, 8000) * (1 - poverty * 0.3))
                school_count = max(1, int(enrollment / np.random.uniform(150, 400)))
                teacher_ratio = round(np.random.uniform(20, 55) * (1 + poverty * 0.3), 1)
                per_capita = int((1 - poverty) * 180000 + np.random.normal(0, 15000))
                per_capita = max(20000, per_capita)

                records.append({
                    "state": state,
                    "district": district,
                    "year": year,
                    "education_level": level,
                    "urban_rural": urban_rural,
                    "dropout_rate_boys": round(dropout_boys, 2),
                    "dropout_rate_girls": round(dropout_girls, 2),
                    "dropout_rate_total": round(dropout_total, 2),
                    "enrollment_total": enrollment,
                    "school_count": school_count,
                    "teacher_student_ratio": teacher_ratio,
                    "toilet_availability_pct": round(toilet_pct, 1),
                    "electricity_pct": round(electricity_pct, 1),
                    "drinking_water_pct": round(water_pct, 1),
                    "poverty_index": round(poverty + np.random.normal(0, 0.03), 3),
                    "literacy_rate": round(literacy + np.random.normal(0, 0.01), 3),
                    "per_capita_income": per_capita,
                })

df = pd.DataFrame(records)
output_path = os.path.join(os.path.dirname(__file__), "school_dropout_data.csv")
df.to_csv(output_path, index=False)
print(f"[OK] Dataset generated: {len(df)} records -> {output_path}")
print(df.head(3).to_string())
