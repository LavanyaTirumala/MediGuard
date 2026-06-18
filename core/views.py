# Standard library
import os
import json
from io import BytesIO
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import pandas as pd
import os
from datetime import datetime
import joblib
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from .models import UploadedDataset, TrainedModel
from .forms import SafeTrainModelForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UploadedDataset, TrainedModel
from .forms import SafeTrainModelForm
import pandas as pd
import numpy as np
import os
import joblib
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix
)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
try:
    from xgboost import XGBClassifier
except ImportError:
    XGBClassifier = None  # XGBoost not installed

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm, LoginForm
from .models import UserProfile, StoreProfile, UploadedDataset, TrainedModel, StoreHealthRecord, Prediction

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_auc_score

# Third-party libraries
import pandas as pd
import numpy as np
import joblib
import requests
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score
)

# Optional XGBoost
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

# Django imports
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_POST

# Local app imports (models and forms)
from .models import (
    UserProfile, StoreProfile, StoreHealthRecord, 
    TrainedModel, Prediction, Report, UploadedDataset,
    TrainedModel, UploadedDataset
)
from .forms import (
    RegisterForm, LoginForm, StoreProfileForm, 
    StoreHealthRecordForm, DatasetUploadForm,
    SafeTrainModelForm
)

from django.shortcuts import render
from django.http import JsonResponse
import pandas as pd
import pandas as pd
from django.contrib import messages

@login_required
def view_inventory(request):
    """Display complete medicine stock inventory from dataset."""
    file_path = "media/medicine_stock_dataset.csv"
    try:
        df = pd.read_csv(file_path)
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    except FileNotFoundError:
        messages.error(request, "Dataset not found. Please upload it first.")
        df = pd.DataFrame(columns=["batch_id", "medicine_name", "type", "quantity", "expiry_date", "status"])

    records = df.to_dict(orient='records')
    total = len(records)
    return render(request, 'core/view_inventory.html', {
        'records': records,
        'total': total
    })


@login_required
def store_dashboard(request):
    """Render IoT-driven dashboard with live sensor data, stock stats, and expiry tracking."""
    try:
        df = pd.read_csv("media/medicine_stock_dataset.csv")
    except FileNotFoundError:
        messages.error(request, "Dataset file not found. Please upload the CSV dataset first.")
        return render(request, "core/store_dashboard.html", {
            "sensor_data": [],
            "expiry_data": [],
            "stock_records": [],
            "active_alerts": [],
        })
    except Exception as e:
        messages.error(request, f"Error loading dataset: {e}")
        return render(request, "core/store_dashboard.html", {
            "sensor_data": [],
            "expiry_data": [],
            "stock_records": [],
            "active_alerts": [],
        })

    # Total stock count
    total_batches = len(df)

    # Sensor live readings (simulate IoT data)
    sensor_data = df.sample(6).to_dict(orient='records')

    # Expiry logic
    df['Days_To_Expiry'] = pd.to_numeric(df.get('Days_To_Expiry', 0), errors='coerce').fillna(0).astype(int)
    expiry_data = df[df['Days_To_Expiry'] <= 30].sort_values('Days_To_Expiry').to_dict(orient='records')

    # Active alerts: expired, rejected, or near-expiry
    active_alerts = df[
        (df['Status'].isin(['EXPIRED', 'REJECTED'])) |
        (df['Days_To_Expiry'] <= 7)
    ]

    context = {
        "sensor_data": sensor_data,
        "expiry_data": expiry_data,
        "stock_records": df,
        "active_alerts": active_alerts,
        "total_batches": total_batches,
    }

    return render(request, "core/store_dashboard.html", context)


from django.http import JsonResponse
import pandas as pd
import os

from django.http import JsonResponse
import pandas as pd
import os
import random

def live_sensor_api(request):
    """Serve live IoT sensor data (auto-refreshed every 5s)."""
    file_path = os.path.join("media", "medicine_stock_dataset.csv")
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        return JsonResponse({"error": "Dataset not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

    # --- Normalize columns ---
    rename_map = {
        "Medicine_Name": "medicine_name",
        "Batch_ID": "batch_id",
        "Temperature(°C)": "temperature",
        "Humidity(%)": "humidity",
        "Pressure(hPa)": "pressure",
        "Status": "status",
    }
    df.rename(columns=lambda c: c.strip(), inplace=True)
    df.rename(columns=rename_map, inplace=True)

    # --- Clean and enforce numeric conversion ---
    for col in ["temperature", "humidity", "pressure"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # --- Random sample (simulate live IoT refresh) ---
    if not df.empty:
        sample = df.sample(n=min(6, len(df)))
        # Add small random fluctuation to simulate sensor changes
        for col in ["temperature", "humidity", "pressure"]:
            if col in sample.columns:
                sample[col] = sample[col].apply(lambda x: round(x + random.uniform(-0.5, 0.5), 2))
    else:
        sample = pd.DataFrame(columns=rename_map.values())

    # --- Convert to dict for JSON response ---
    data = sample.to_dict(orient="records")

    response = JsonResponse(data, safe=False)
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response



@login_required
def alerts_list(request):
    """Display current stock alerts (expiry, rejected, quality breaches)."""
    try:
        df = pd.read_csv("media/medicine_stock_dataset.csv")
    except Exception as e:
        messages.error(request, f"Error reading stock dataset: {e}")
        df = pd.DataFrame(columns=["Batch_ID", "Medicine_Name", "Status", "Days_To_Expiry"])

    # Identify alerts
    expired = df[df["Days_To_Expiry"] <= 0]
    near_expiry = df[(df["Days_To_Expiry"] > 0) & (df["Days_To_Expiry"] <= 30)]
    rejected = df[df["Status"] == "REJECTED"]

    alerts = []

    # Expired alerts
    for _, row in expired.iterrows():
        alerts.append({
            "batch_id": row["Batch_ID"],
            "medicine": row["Medicine_Name"],
            "type": "Expired",
            "urgency": "Critical",
            "message": f"{row['Medicine_Name']} expired already.",
            "color": "red"
        })

    # Near expiry
    for _, row in near_expiry.iterrows():
        alerts.append({
            "batch_id": row["Batch_ID"],
            "medicine": row["Medicine_Name"],
            "type": "Near Expiry",
            "urgency": "High",
            "message": f"{row['Medicine_Name']} expires in {row['Days_To_Expiry']} days.",
            "color": "orange"
        })

    # Rejected batches
    for _, row in rejected.iterrows():
        alerts.append({
            "batch_id": row["Batch_ID"],
            "medicine": row["Medicine_Name"],
            "type": "Rejected Batch",
            "urgency": "Medium",
            "message": f"{row['Medicine_Name']} was marked as REJECTED.",
            "color": "yellow"
        })

    # Sort by urgency and expiry days
    alerts_sorted = sorted(alerts, key=lambda x: (x["urgency"], x["batch_id"]))

    return render(request, "core/alerts_list.html", {"alerts": alerts_sorted})


@login_required
def import_aimed_dataset(request):
    profile = request.user.profile
    if profile.role != 'admin':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = DatasetUploadForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save(commit=False)
            dataset.owner = request.user
            try:
                # Read CSV to get metadata
                df = pd.read_csv(request.FILES['file'])
                dataset.rows_count = len(df)
                dataset.columns_info = {col: str(df[col].dtype) for col in df.columns}
                dataset.save()

                messages.success(request, 'Dataset imported successfully!')
                return redirect('dashboard')
            except Exception as e:
                messages.error(request, f'Error importing CSV: {e}')
    else:
        form = DatasetUploadForm()

    return render(request, 'core/import_dataset.html', {'form': form})


@login_required
def delete_dataset(request, dataset_id):
    """Allow admin to delete an uploaded dataset."""
    dataset = get_object_or_404(UploadedDataset, id=dataset_id)

    if not request.user.is_superuser and not request.user.profile.role == 'admin':
        messages.error(request, "You are not authorized to delete datasets.")
        return redirect('dashboard')  # ensure this URL exists

    if os.path.exists(dataset.file.path):
        os.remove(dataset.file.path)
    dataset.delete()
    messages.success(request, "Dataset deleted successfully!")
    return redirect('dashboard')
# ==============================
#       HOME & AUTH VIEWS
# ==============================
def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/home.html')


# ==============================
#       AUTHENTICATION VIEWS
# ==============================
def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Save the user
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.save()

            # Assign role to UserProfile
            role = form.cleaned_data.get('role', 'store')
            UserProfile.objects.update_or_create(user=user, defaults={'role': role})

            # Create store profile if applicable
            if role == 'store':
                StoreProfile.objects.get_or_create(user=user)

            messages.success(request, '🎉 Account created successfully! Please log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()

    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    """Handles user login."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('dashboard')
            else:
                messages.error(request, '❌ Invalid username or password.')
        else:
            messages.error(request, 'Please fill in all fields correctly.')
    else:
        form = LoginForm()

    return render(request, 'core/login.html', {'form': form})


@login_required
def logout_view(request):
    """Logs the user out and redirects to home."""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


# ==============================
#           DASHBOARD
# ==============================
import pandas as pd
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
import pandas as pd
import os

from datetime import datetime
import os
import pandas as pd
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from datetime import datetime
import os
import pandas as pd
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import UploadedDataset, TrainedModel, StoreHealthRecord, Prediction

@login_required
def dashboard(request):
    profile = request.user.profile

    # === ADMIN DASHBOARD ===
    if profile.role == 'admin':
        datasets = UploadedDataset.objects.filter(owner=request.user)
        models = TrainedModel.objects.filter(owner=request.user)
        total_predictions = Prediction.objects.count()
        return render(request, 'core/admin_dashboard.html', {
            'datasets': datasets,
            'models': models,
            'total_predictions': total_predictions
        })

    # === DOCTOR DASHBOARD ===
    elif profile.role == 'doctor':
        stores_records = StoreHealthRecord.objects.filter(
            store__in=Prediction.objects.values("store")
        )
        total_stores = stores_records.values('store').distinct().count()
        predictions_qs = Prediction.objects.filter(
            store__in=stores_records.values('store')
        )
        recent_predictions = predictions_qs.order_by('-created_at')[:10]
        high_risk_cases = predictions_qs.filter(risk_level__iexact='high').count()

        return render(request, 'core/doctor_dashboard.html', {
            'total_stores': total_stores,
            'recent_predictions': recent_predictions,
            'high_risk_cases': high_risk_cases,
            'stores_records': stores_records,
        })

    # === STORE DASHBOARD ===
    else:
        health_records = StoreHealthRecord.objects.filter(store=request.user)
        predictions = Prediction.objects.filter(store=request.user)
        file_path = os.path.join("media", "medicine_stock_dataset.csv")

        # --- Load CSV safely ---
        try:
            df = pd.read_csv(file_path)
            if df.empty:
                raise ValueError("Dataset is empty")
        except FileNotFoundError:
            messages.warning(request, "Dataset not found. Please upload a CSV file first.")
            df = pd.DataFrame(columns=[
                "Batch_ID", "Medicine_Name", "Temperature(°C)", "Humidity(%)",
                "Pressure(hPa)", "Status", "Expiry_Date"
            ])
        except Exception as e:
            messages.error(request, f"Error reading dataset: {e}")
            df = pd.DataFrame(columns=[
                "Batch_ID", "Medicine_Name", "Temperature(°C)", "Humidity(%)",
                "Pressure(hPa)", "Status", "Expiry_Date"
            ])

        # --- Normalize columns ---
        df.rename(columns=lambda c: c.strip(), inplace=True)
        rename_map = {
            "Temperature(°C)": "temperature",
            "Humidity(%)": "humidity",
            "Pressure(hPa)": "pressure",
            "Batch_ID": "batch_id",
            "Medicine_Name": "medicine_name",
            "Status": "status",  # ✅ Added fix here
            "Expiry_Date": "expiry_date",
        }
        df.rename(columns=rename_map, inplace=True)

        # --- Ensure numeric sensor data ---
        for col in ["temperature", "humidity", "pressure"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

        # --- Compute total medicine batches ---
        total_batches = len(df)

        # --- Identify active alerts (expired or rejected) ---
        if not df.empty and "status" in df.columns:
            df["status"] = df["status"].astype(str).str.upper().str.strip()
            active_alerts = df[df["status"].isin(["EXPIRED", "REJECTED"])].to_dict(orient="records")
        else:
            active_alerts = []

        # --- Simulated live sensor data ---
        sensor_data = df.sample(n=min(6, len(df))).to_dict(orient="records") if not df.empty else []

        # --- Expiry Summary ---
        expiry_data = []
        today = datetime.now().date()
        if not df.empty and "expiry_date" in df.columns:
            for _, row in df.iterrows():
                try:
                    expiry_date = pd.to_datetime(row["expiry_date"]).date()
                    days_to_expiry = (expiry_date - today).days
                except Exception:
                    expiry_date = None
                    days_to_expiry = None
                expiry_data.append({
                    "batch_id": row.get("batch_id", "Unknown"),
                    "medicine_name": row.get("medicine_name", "Unknown"),
                    "expiry_date": expiry_date,
                    "days_to_expiry": days_to_expiry
                })

        # --- Chart Data for Environmental Trends ---
        if not df.empty:
            chart_labels = df["batch_id"].astype(str).tolist()[:10]
            temperature_data = df["temperature"].astype(float).tolist()[:10] if "temperature" in df.columns else []
            humidity_data = df["humidity"].astype(float).tolist()[:10] if "humidity" in df.columns else []
            pressure_data = df["pressure"].astype(float).tolist()[:10] if "pressure" in df.columns else []
        else:
            chart_labels, temperature_data, humidity_data, pressure_data = [], [], [], []

        # --- Render Dashboard ---
        return render(request, 'core/store_dashboard.html', {
            'health_records': health_records,
            'predictions': predictions,
            'sensor_data': sensor_data,
            'expiry_data': expiry_data,
            'total_batches': total_batches,
            'active_alerts': active_alerts,
            'chart_labels': chart_labels,
            'temperature_data': temperature_data,
            'humidity_data': humidity_data,
            'pressure_data': pressure_data,
        })

    
@login_required
def upload_dataset(request):
    profile = request.user.profile
    if profile.role not in ['admin', 'store']:
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = DatasetUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES.get('file')
            if not uploaded_file:
                messages.error(request, "No file uploaded.")
                return redirect('upload_dataset')

            # Validate CSV
            if not uploaded_file.name.endswith('.csv'):
                messages.error(request, 'Only CSV files are allowed.')
                return redirect('upload_dataset')

            try:
                df = pd.read_csv(uploaded_file)
            except Exception as e:
                messages.error(request, f'Invalid CSV file: {e}')
                return redirect('upload_dataset')

            # Save Dataset instance
            dataset = form.save(commit=False)
            dataset.owner = request.user
            dataset.filename = uploaded_file.name
            dataset.rows_count = len(df)
            dataset.columns_info = {col: str(df[col].dtype) for col in df.columns}

            # Optional fields (name/description)
            if hasattr(form.fields, 'name') and not form.cleaned_data.get('name'):
                dataset.name = uploaded_file.name.split('/')[-1].replace('.csv', '')
            if hasattr(form.fields, 'description') and not form.cleaned_data.get('description'):
                dataset.description = ''

            dataset.save()
            messages.success(request, f'Dataset "{uploaded_file.name}" uploaded successfully.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Form is invalid. Please try again.')
    else:
        form = DatasetUploadForm()
        # Safely set optional fields
        if 'name' in form.fields:
            form.fields['name'].required = False
        if 'description' in form.fields:
            form.fields['description'].required = False

    return render(request, 'core/upload_dataset.html', {'form': form})
# ==============================
#       store PROFILE
# ==============================
@login_required
def store_profile(request):
    profile = request.user.profile

    # Allow only stores
    if profile.role != 'store':
        messages.error(request, 'Only stores can access this section.')
        return redirect('dashboard')

    # Fetch or create profile
    store_profile, _ = StoreProfile.objects.get_or_create(user=request.user)

    # Fetch store-related history & predictions
    health_records = StoreHealthRecord.objects.filter(store=request.user)
    predictions = Prediction.objects.filter(store=request.user)

    if request.method == "POST":
        form = StoreProfileForm(request.POST, instance=store_profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("store_profile")
    else:
        form = StoreProfileForm(instance=store_profile)

    return render(
        request,
        "core/store_profile.html",
        {
            "form": form,
            "health_records": health_records,
            "predictions": predictions,
        },
    )

# ==============================
#       store HEALTH RECORDS
# ==============================

@login_required
def add_health_record(request):
    profile = request.user.profile
    if profile.role != 'store':
        messages.error(request, 'Only stores can add health records.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = StoreHealthRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.store = request.user
            record.save()
            messages.success(request, 'Health record added successfully.')
            return redirect('predict_disease', record_id=record.id)
    else:
        form = StoreHealthRecordForm()
    
    return render(request, 'core/add_health_record.html', {'form': form})


@login_required
def health_records(request):
    profile = request.user.profile
    if profile.role != 'store':
        messages.error(request, 'Only stores can view health records.')
        return redirect('dashboard')
    
    records = StoreHealthRecord.objects.filter(store=request.user)
    return render(request, 'core/health_records.html', {'records': records})
# ==============================
#       DISEASE PREDICTION
# ==============================
@login_required
def predict_disease(request, record_id):
    record = get_object_or_404(StoreHealthRecord, id=record_id)
    models = TrainedModel.objects.all()
    predictions_data = []
    overall_confidence = []

    for model in models:
        try:
            model_data = joblib.load(model.model_file.path)
            ml_model = model_data.get('model')
            feature_columns = model_data.get('feature_columns', [])

            # Prepare store input
            input_dict = {
                'age': record.age,
                'sex': 1 if record.sex == 'M' else 0,
                'bmi': record.bmi,
                'systolic_bp': record.systolic_bp,
                'diastolic_bp': record.diastolic_bp,
                'heart_rate': record.heart_rate,
            }

            input_df = pd.DataFrame([input_dict])
            for col in feature_columns:
                if col not in input_df.columns:
                    input_df[col] = np.nan

            # Preprocessor handling
            preprocessor = getattr(getattr(ml_model, 'named_steps', {}), 'get', lambda x, y=None: None)('preprocessor', None)
            if preprocessor:
                numeric_features = preprocessor.transformers_[0][2]
                categorical_features = preprocessor.transformers_[1][2]
            else:
                numeric_features = [col for col in input_df.columns if input_df[col].dtype != 'object']
                categorical_features = [col for col in input_df.columns if input_df[col].dtype == 'object']

            for col in numeric_features:
                if col in input_df.columns:
                    input_df[col] = pd.to_numeric(input_df[col], errors='coerce').fillna(0.0)
            for col in categorical_features:
                if col in input_df.columns:
                    input_df[col] = input_df[col].astype(str).fillna('Unknown')

            # Reorder columns
            input_df = input_df[feature_columns]

            # Predict
            if hasattr(ml_model, "predict_proba"):
                prediction_prob = float(ml_model.predict_proba(input_df)[0][1])
            else:
                raw_score = float(ml_model.decision_function(input_df))
                prediction_prob = 1 / (1 + np.exp(-raw_score))

            overall_confidence.append(prediction_prob)

            # Risk level mapping
            if prediction_prob < 0.3:
                risk_level = 'low'
            elif prediction_prob < 0.6:
                risk_level = 'moderate'
            elif prediction_prob < 0.8:
                risk_level = 'high'
            else:
                risk_level = 'critical'

            recommendations = generate_recommendations(model.disease_type, risk_level, record)

            predictions_data.append({
                'disease': model.disease_type,
                'probability': round(prediction_prob * 100, 1),
                'risk_level': risk_level,
                'recommendations': recommendations
            })

        except Exception as e:
            print(f"⚠️ Prediction error for {getattr(model, 'disease_type', 'Unknown')}: {e}")
            continue

    # Overall stats
    overall_prob = float(np.mean(overall_confidence)) if overall_confidence else 0.0
    if overall_prob < 0.3:
        overall_risk = 'Low'
    elif overall_prob < 0.6:
        overall_risk = 'Moderate'
    elif overall_prob < 0.8:
        overall_risk = 'High'
    else:
        overall_risk = 'Critical'

    risk_distribution = {
        'Low': round((1 - overall_prob) * 100, 1),
        'Moderate': round(overall_prob * 50, 1),
        'High': round(overall_prob * 30, 1),
    }

    # --- Prepare report session ---
    request.session['health_predictions'] = predictions_data
    request.session['overall_risk'] = overall_risk
    request.session['overall_prob'] = round(overall_prob * 100, 1)
    user_name = request.user.get_full_name() or request.user.username

    request.session['health_prediction'] = {
        'user_name': user_name,
        'input_data': {
            'age': record.age,
            'sex': record.sex,
            'bmi': record.bmi,
            'systolic_bp': record.systolic_bp,
            'diastolic_bp': record.diastolic_bp,
            'heart_rate': record.heart_rate,
        },
        'recommendations': predictions_data[0]['recommendations'] if predictions_data else [],
    }

    # --- Generate PDF report ---
    pdf_path = generate_health_report(user_name, record.__dict__, predictions_data[0] if predictions_data else {})

    # --- Prepare email data ---
    metrics = {
        "BMI": {"value": record.bmi, "status": "Normal"},
        "Blood Pressure": {"value": f"{record.systolic_bp}/{record.diastolic_bp} mmHg", "status": "Normal"},
        "Heart Rate": {"value": f"{record.heart_rate} bpm", "status": "Normal"}
    }
    prob_dist = {
        "Low": min(100, int(overall_prob * 100)),
        "Moderate": max(0, 100 - int(overall_prob * 100)),
        "High": 0
    }

    # --- Send email immediately ---
    send_health_report_email(
        to_email=request.user.email,
        user_name=user_name,
        health_data=record.__dict__,
        prediction_pdf_path=pdf_path,
        risk_level=overall_risk,
        confidence=int(overall_prob * 100),
        metrics=metrics,
        prob_dist=prob_dist,
        recommendations=predictions_data[0]['recommendations'] if predictions_data else []
    )

    messages.success(request, "✅ Health report generated and sent to your email!")

    # Render result page
    context = {
        'record': record,
        'predictions': predictions_data,
        'overall_prob': round(overall_prob * 100, 1),
        'overall_risk': overall_risk,
        'risk_distribution': risk_distribution,
        'recommendations': predictions_data[0]['recommendations'] if predictions_data else [],
        'user_email': request.user.email,
        'confidence_level': round(overall_prob * 100, 1)
    }
    return render(request, 'core/prediction_results.html', context)


def generate_recommendations(disease_type, risk_level, record):
    """Generate personalized health recommendations based on disease and risk level."""
    recommendations = []
    
    base_recommendations = {
        'diabetes': [
            'Monitor blood glucose levels regularly',
            'Maintain a balanced diet low in refined sugars',
            'Exercise for at least 150 minutes per week',
            'Maintain healthy weight (BMI < 25)',
            'Schedule regular check-ups with your doctor'
        ],
        'hypertension': [
            'Reduce sodium intake to less than 2,300mg per day',
            'Exercise regularly (150 min/week)',
            'Maintain healthy weight',
            'Limit alcohol consumption',
            'Manage stress through meditation or yoga'
        ],
        'heart_disease': [
            'Reduce saturated fat intake',
            'Increase physical activity gradually',
            'Quit smoking if applicable',
            'Monitor cholesterol levels',
            'Take prescribed medications as directed'
        ],
        'ckd': [
            'Monitor kidney function regularly',
            'Control blood pressure',
            'Reduce protein intake as advised',
            'Limit sodium and potassium',
            'Stay hydrated appropriately'
        ],
        'copd': [
            'Avoid air pollutants and smoke',
            'Use prescribed inhalers correctly',
            'Exercise as tolerated',
            'Get flu and pneumonia vaccines',
            'Maintain healthy weight'
        ],
        'asthma': [
            'Identify and avoid triggers',
            'Use rescue inhaler as needed',
            'Take controller medication daily',
            'Monitor peak flow regularly',
            'Have an asthma action plan'
        ]
    }
    
    recommendations = base_recommendations.get(disease_type, [])
    
    if risk_level == 'critical':
        recommendations.insert(0, 'URGENT: Schedule an appointment with your doctor immediately')
    elif risk_level == 'high':
        recommendations.insert(0, 'Schedule an appointment with your doctor within the next week')
    
    return recommendations


@login_required
def prediction_detail(request, prediction_id):
    pred = get_object_or_404(Prediction, id=prediction_id)

    return render(request, "core/prediction_detail.html", {
        "prediction": pred
    })

@login_required
def delete_dataset(request, dataset_id):
    profile = request.user.profile
    if profile.role != 'admin':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')

    dataset = get_object_or_404(UploadedDataset, id=dataset_id, owner=request.user)
    dataset.delete()
    messages.success(request, 'Dataset deleted successfully.')
    return redirect('dashboard')

# ==============================
#   Utility: JSON-safe cleaner
# ==============================
def safe_json(obj):
    """Recursively convert numpy data types into Python-native JSON-safe types."""
    if isinstance(obj, (np.generic,)):
        return obj.item()
    elif isinstance(obj, (np.ndarray,)):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {str(k): safe_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [safe_json(v) for v in obj]
    else:
        return obj


# ==============================
#      ADMIN: MODEL TRAINING
# ==============================
@login_required
def train_model(request, dataset_id):
    dataset = get_object_or_404(UploadedDataset, id=dataset_id, owner=request.user)

    # === Load CSV safely ===
    try:
        df = pd.read_csv(dataset.file.path)
    except Exception as e:
        messages.error(request, f"Failed to load dataset: {e}")
        return redirect('dashboard')

    # === Setup Target Column (Binary: Expired / Not Expired) ===
    if "Days_To_Expiry" not in df.columns:
        messages.error(request, "Column 'Days_To_Expiry' not found in dataset.")
        return redirect('dashboard')

    # Create binary target for expiry prediction
    df["Is_Expired"] = (df["Days_To_Expiry"] <= 0).astype(int)
    target_column = "Is_Expired"

    # Drop irrelevant / ID columns
    non_predictive = [
        'Batch_ID', 'Medicine_Name', 'Manufacturing_Date', 'Expiry_Date',
        'Status'  # don’t use status as input, it’s derived
    ]
    feature_columns = [c for c in df.columns if c not in non_predictive + [target_column]]

    X = df[feature_columns].copy()
    y = df[target_column].copy()

    # === Detect numeric & categorical columns ===
    numeric_features = X.select_dtypes(include=['int64', 'float64']).columns.tolist()
    categorical_features = X.select_dtypes(include=['object']).columns.tolist()

    # Convert temperature etc. if string-type numeric
    for col in categorical_features.copy():
        try:
            X[col] = pd.to_numeric(X[col])
            numeric_features.append(col)
            categorical_features.remove(col)
        except Exception:
            pass

    # Fill missing values
    X[numeric_features] = X[numeric_features].fillna(X[numeric_features].median())
    X[categorical_features] = X[categorical_features].fillna("Unknown")

    # === Handle POST (Training Request) ===
    if request.method == 'POST':
        form = SafeTrainModelForm(request.POST)
        if form.is_valid():
            algorithm = form.cleaned_data['algorithm']
            test_size = form.cleaned_data['test_size']

            try:
                # === Preprocessor ===
                preprocessor = ColumnTransformer([
                    ('num', Pipeline([
                        ('imputer', SimpleImputer(strategy='median')),
                        ('scaler', StandardScaler())
                    ]), numeric_features),
                    ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
                ])

                # === Model Options ===
                model_dict = {
                    'logreg': LogisticRegression(max_iter=1000),
                    'rf': RandomForestClassifier(
                        n_estimators=200, max_depth=12, random_state=42, n_jobs=-1
                    ),
                    'dt': DecisionTreeClassifier(max_depth=10, random_state=42),
                    'knn': KNeighborsClassifier(n_neighbors=5),
                    'svm': SVC(kernel='rbf', probability=True, random_state=42),
                }

                # Use XGBoost if available
                try:
                    from xgboost import XGBClassifier
                    model_dict['xgb'] = XGBClassifier(
                        n_estimators=200, max_depth=6, learning_rate=0.1,
                        random_state=42, eval_metric='logloss', use_label_encoder=False
                    )
                except ImportError:
                    pass

                model = model_dict.get(algorithm)
                if model is None:
                    messages.error(request, f"Algorithm '{algorithm}' not supported.")
                    return redirect('train_model', dataset_id=dataset.id)

                pipeline = Pipeline([
                    ('preprocessor', preprocessor),
                    ('model', model)
                ])

                # === Split data ===
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=42, stratify=y
                )

                # === Train ===
                pipeline.fit(X_train, y_train)

                # === Evaluate ===
                y_pred = pipeline.predict(X_test)
                y_proba = (
                    pipeline.predict_proba(X_test)[:, 1]
                    if hasattr(model, "predict_proba")
                    else None
                )

                metrics = {
                    "accuracy": round(float(accuracy_score(y_test, y_pred)), 3),
                    "precision": round(float(precision_score(y_test, y_pred, average="weighted", zero_division=0)), 3),
                    "recall": round(float(recall_score(y_test, y_pred, average="weighted", zero_division=0)), 3),
                    "f1": round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0)), 3),
                }

                if y_proba is not None and len(np.unique(y_test)) == 2:
                    metrics["auc"] = round(float(roc_auc_score(y_test, y_proba)), 3)
                else:
                    metrics["auc"] = None

                # === Confusion Matrix ===
                cm_array = safe_json(confusion_matrix(y_test, y_pred).tolist())

                # === Feature Importance ===
                feature_importance = {}
                final_model = pipeline.named_steps['model']

                try:
                    feature_names = pipeline.named_steps['preprocessor'].get_feature_names_out(feature_columns)
                except Exception:
                    feature_names = feature_columns

                if hasattr(final_model, "feature_importances_"):
                    importances = safe_json(final_model.feature_importances_)
                    feature_importance = dict(zip(feature_names, importances))
                elif hasattr(final_model, "coef_"):
                    importances = safe_json(np.abs(final_model.coef_).flatten())
                    feature_importance = dict(zip(feature_names, importances))

                # === Save model ===
                from django.conf import settings
                model_dir = os.path.join(settings.MEDIA_ROOT, "models")
                os.makedirs(model_dir, exist_ok=True)

                filename = f"{algorithm}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pkl"
                model_path = os.path.join(model_dir, filename)

                # Save after full fit (not before!)
                joblib.dump({
                    "model": pipeline,
                    "feature_columns": feature_columns,
                    "target": target_column,
                    "trained_on": len(X_train)
                }, model_path, compress=3)

                # === Record in DB ===
                TrainedModel.objects.create(
                    owner=request.user,
                    dataset=dataset,
                    name=dict(form.fields["algorithm"].choices)[algorithm],
                    algorithm=algorithm,
                    target_column=target_column,
                    metrics=safe_json(metrics),
                    confusion_matrix=safe_json(cm_array),
                    training_params=safe_json({
                        "test_size": test_size,
                        "features": feature_columns,
                        "target": target_column
                    }),
                    model_file=f"models/{filename}",
                    feature_importance=safe_json(feature_importance),
                )

                messages.success(request, f"✅ Model trained successfully! Accuracy: {metrics['accuracy']*100}%")
                return redirect('dashboard')

            except Exception as e:
                import traceback
                err = traceback.format_exc(limit=2)
                messages.error(request, f"⚠️ Training failed: {e}\nDetails: {err}")
                return redirect('dashboard')

    else:
        form = SafeTrainModelForm()

    return render(request, 'core/train_model.html', {'form': form, 'dataset': dataset})


# ==============================
#       MODEL DETAILS VIEW
# ==============================
@login_required
def model_details(request, model_id):
    model = get_object_or_404(TrainedModel, id=model_id)

    metrics = model.metrics or {}
    metrics_safe = {
        'accuracy': metrics.get('accuracy', 0),
        'precision': metrics.get('precision', 0),
        'recall': metrics.get('recall', 0),
        'f1_score': metrics.get('f1', 0),
        'auc_score': metrics.get('auc', 0),
    }

    cm = model.confusion_matrix or [[0, 0], [0, 0]]
    confusion_dict = {
        'true_negatives': cm[0][0],
        'false_positives': cm[0][1],
        'false_negatives': cm[1][0],
        'true_positives': cm[1][1],
    }

    feature_importance = getattr(model, 'feature_importance', {}) or {}

    return render(request, 'core/model_details.html', {
        'model': model,
        'metrics': metrics_safe,
        'confusion_matrix': confusion_dict,
        'feature_importance': feature_importance,
    })

@login_required
def model_comparison(request):
    profile = request.user.profile
    if profile.role != 'admin':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')

    models = TrainedModel.objects.filter(owner=request.user)
    return render(request, 'core/model_comparison.html', {'models': models})

@login_required
def delete_model(request, model_id):
    profile = request.user.profile
    if profile.role != 'admin':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')

    model = get_object_or_404(TrainedModel, id=model_id, owner=request.user)
    model.delete()
    messages.success(request, 'Model deleted successfully.')
    return redirect('dashboard')


# ==============================
#       REPORT GENERATION
# ==============================

@login_required
def generate_report(request, record_id):
    """Generate a comprehensive health report."""
    record = get_object_or_404(StoreHealthRecord, id=record_id)
    predictions = Prediction.objects.filter(health_record=record)
    
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Header
    p.setFont("Helvetica-Bold", 20)
    p.drawString(50, height - 50, "MediGuard - Smart Medical Inventory Analytics and Alerting Platform Report")
    
    p.setFont("Helvetica", 10)
    p.drawString(50, height - 70, f"store: {request.user.get_full_name() or request.user.username}")
    p.drawString(50, height - 85, f"Date: {datetime.now().strftime('%B %d, %Y')}")
    
    # Vital Signs
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, height - 120, "Vital Signs")
    
    p.setFont("Helvetica", 10)
    y = height - 140
    vitals = [
        f"Age: {record.age} years",
        f"BMI: {record.bmi}",
        f"Blood Pressure: {record.systolic_bp}/{record.diastolic_bp} mmHg",
        f"Heart Rate: {record.heart_rate} bpm",
        f"Temperature: {record.temperature_c}°C"
    ]
    for vital in vitals:
        p.drawString(70, y, vital)
        y -= 15
    
    # Predictions
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y - 20, "Disease Risk Predictions")
    
    p.setFont("Helvetica", 10)
    y -= 40
    for pred in predictions:
        p.drawString(70, y, f"{pred.disease_type.upper()}: {pred.prediction_probability*100:.1f}% ({pred.risk_level})")
        y -= 15
    
    # Recommendations
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y - 20, "Recommendations")
    
    p.setFont("Helvetica", 10)
    y -= 40
    for pred in predictions:
        if pred.recommendations:
            for rec in pred.recommendations[:3]:
                p.drawString(70, y, f"• {rec}")
                y -= 12
    
    p.showPage()
    p.save()
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="health_report_{record_id}.pdf"'
    return response

# ==============================
#       DOWNLOAD OR EMAIL REPORT
# ==============================
from django.http import FileResponse
from django.contrib import messages
from django.shortcuts import redirect
from .utils import generate_health_report, send_health_report_email  # Make sure you import your helpers
from django.template.loader import render_to_string

@login_required
def download_or_email_report(request, action='download'):
    """
    Generate PDF health report and either:
    - Download it
    - Or email it to the user as a fully styled HTML email with PDF attachment
    """
    prediction_data = request.session.get('health_prediction')
    if not prediction_data:
        messages.error(request, "No prediction data available to generate report.")
        return redirect('dashboard')

    user_name = prediction_data.get('user_name', request.user.username)
    health_data = prediction_data.get('input_data', {})
    recommendations = prediction_data.get('recommendations', [])

    # Optional: get risk level & probability for email display
    overall_risk = request.session.get('overall_risk', 'Low')
    overall_prob = request.session.get('overall_prob', 0)

    # Generate PDF report
    pdf_path = generate_health_report(user_name, health_data, prediction_data)

    if action == 'email':
        # Optional: metrics & risk distribution for HTML email
        metrics = {
            "BMI": {"value": health_data.get("bmi", "N/A"), "status": "Normal"},
            "Blood Pressure": {"value": f"{health_data.get('systolic_bp','')}/{health_data.get('diastolic_bp','')} mmHg", "status": "Normal"},
            "Heart Rate": {"value": f"{health_data.get('heart_rate','')} bpm", "status": "Normal"}
        }
        prob_dist = {
            "Low": min(100, int(overall_prob)),
            "Moderate": max(0, 100 - int(overall_prob)),
            "High": 0
        }

        # Send email
        send_health_report_email(
            to_email=request.user.email,
            user_name=user_name,
            health_data=health_data,
            prediction_pdf_path=pdf_path,
            risk_level=overall_risk,
            confidence=int(overall_prob),
            metrics=metrics,
            prob_dist=prob_dist,
            recommendations=recommendations
        )
        messages.success(request, "✅ Health report sent to your email successfully!")
        return redirect('dashboard')

    # Default: download PDF
    return FileResponse(open(pdf_path, 'rb'), as_attachment=True, filename=os.path.basename(pdf_path))


from django.core.mail import EmailMessage
from django.conf import settings
from django.template.loader import render_to_string
import os

def send_health_report_email(to_email, user_name, health_data, prediction_pdf_path, risk_level="Low", confidence=70, metrics=None, prob_dist=None, recommendations=None):
    """
    Send a rich HTML health report email with a PDF attachment.
    """
    # Fallback values
    metrics = metrics or {}
    prob_dist = prob_dist or {"Low": 75, "Moderate": 20, "High": 5}
    recommendations = recommendations or []

    # Render HTML template as string
    html_content = render_to_string('core/health_report.html', {
        "user_name": user_name,
        "health_data": health_data,
        "risk_level": risk_level,
        "confidence": confidence,
        "metrics": metrics,
        "prob_dist": prob_dist,
        "recommendations": recommendations,
    })

    subject = "Automated Medicine Storage System with Environmental & Safety Alerts Report"
    email = EmailMessage(
        subject=subject,
        body=html_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[to_email],
    )

    email.content_subtype = "html"  # Important: render as HTML
    email.attach_file(prediction_pdf_path)
    email.send(fail_silently=False)


import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def generate_health_report(user_name, health_data, prediction):
    """Generate and save a health report as a PDF file."""
    reports_dir = os.path.join("media", "reports")
    os.makedirs(reports_dir, exist_ok=True)

    filename = f"health_report_{user_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    pdf_path = os.path.join(reports_dir, filename)

    c = canvas.Canvas(pdf_path, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, height - 50, "MediGuard - Smart Medical Inventory Analytics and Alerting Platform Report")

    c.setFont("Helvetica", 10)
    c.drawString(50, height - 70, f"store: {user_name}")
    c.drawString(50, height - 85, f"Generated On: {datetime.now().strftime('%B %d, %Y, %I:%M %p')}")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 120, "Health Details")

    y = height - 140
    for key, val in health_data.items():
        c.drawString(70, y, f"{key.capitalize()}: {val}")
        y -= 15

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y - 20, "Recommendations")

    c.setFont("Helvetica", 10)
    y -= 40
    for rec in prediction.get("recommendations", []):
        c.drawString(70, y, f"• {rec}")
        y -= 12

    c.showPage()
    c.save()
    return pdf_path

