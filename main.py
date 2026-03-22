from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import math

app = FastAPI()

# Data
doctors = [
    {"id": 1, "name": "Dr. Smith", "specialization": "Cardiologist", "fee": 1000, "experience_years": 10, "is_available": True},
    {"id": 2, "name": "Dr. Adams", "specialization": "Dermatologist", "fee": 800, "experience_years": 5, "is_available": True},
    {"id": 3, "name": "Dr. Jones", "specialization": "Pediatrician", "fee": 600, "experience_years": 8, "is_available": True},
    {"id": 4, "name": "Dr. Taylor", "specialization": "General", "fee": 500, "experience_years": 15, "is_available": True},
    {"id": 5, "name": "Dr. Brown", "specialization": "Neurologist", "fee": 1500, "experience_years": 12, "is_available": True},
    {"id": 6, "name": "Dr. White", "specialization": "Dermatologist", "fee": 700, "experience_years": 3, "is_available": False},
]

appointments = []
appt_counter = 1


@app.get("/")
def home():
    return {"message": "Welcome to MediCare Clinic"}


@app.get("/doctors/summary")
def get_doctors_summary():
    total_doctors = len(doctors)
    available_count = sum(1 for d in doctors if d["is_available"])
    
    if not doctors:
        return {"total_doctors": 0}
        
    most_experienced_doctor = max(doctors, key=lambda x: x["experience_years"])["name"]
    cheapest_consultation_fee = min(doctors, key=lambda x: x["fee"])["fee"]
    
    specializations = {}
    for d in doctors:
        spec = d["specialization"]
        specializations[spec] = specializations.get(spec, 0) + 1
        
    return {
        "total_doctors": total_doctors,
        "available_count": available_count,
        "most_experienced_doctor": most_experienced_doctor,
        "cheapest_consultation_fee": cheapest_consultation_fee,
        "specializations": specializations
    }


def filter_doctors_logic(doctor, specialization, max_fee, min_experience, is_available):
    if specialization is not None and doctor["specialization"].lower() != specialization.lower():
        return False
    if max_fee is not None and doctor["fee"] > max_fee:
        return False
    if min_experience is not None and doctor["experience_years"] < min_experience:
        return False
    if is_available is not None and doctor["is_available"] != is_available:
        return False
    return True

@app.get("/doctors/filter")
def filter_doctors(
    specialization: Optional[str] = None,
    max_fee: Optional[int] = None,
    min_experience: Optional[int] = None,
    is_available: Optional[bool] = None
):
    filtered = [
        d for d in doctors 
        if filter_doctors_logic(d, specialization, max_fee, min_experience, is_available)
    ]
    return {"total_found": len(filtered), "doctors": filtered}


@app.get("/doctors/search")
def search_doctors(keyword: str = Query(..., min_length=1)):
    keyword = keyword.lower()
    results = [d for d in doctors if keyword in d["name"].lower() or keyword in d["specialization"].lower()]
    if not results:
        return {"message": f"No doctors found matching '{keyword}'", "total_found": 0, "doctors": []}
    return {"total_found": len(results), "doctors": results}


@app.get("/doctors/sort")
def sort_doctors(
    sort_by: str = Query("fee", description="Sort by: fee, name, experience_years"),
    order: str = Query("asc", description="Order: asc or desc")
):
    if sort_by not in ["fee", "name", "experience_years"]:
        raise HTTPException(status_code=400, detail="Invalid sort_by value. Must be fee, name, or experience_years.")
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order value. Must be asc or desc.")
        
    reverse = (order == "desc")
    sorted_doctors = sorted(doctors, key=lambda x: x[sort_by], reverse=reverse)
    return {
        "sort_by": sort_by,
        "order": order,
        "doctors": sorted_doctors
    }


@app.get("/doctors/page")
def paginate_doctors(page: int = Query(1, ge=1), limit: int = Query(3, ge=1)):
    start = (page - 1) * limit
    end = start + limit
    total = len(doctors)
    total_pages = math.ceil(total / limit)
    return {
        "total": total,
        "total_pages": total_pages,
        "page": page,
        "limit": limit,
        "doctors": doctors[start:end]
    }

@app.get("/doctors/browse")
def browse_doctors(
    keyword: Optional[str] = None,
    sort_by: str = Query("fee"),
    order: str = Query("asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(4, ge=1)
):
    # Filter
    filtered = doctors
    if keyword:
        kw = keyword.lower()
        filtered = [d for d in filtered if kw in d["name"].lower() or kw in d["specialization"].lower()]
        
    # Sort
    if sort_by not in ["fee", "name", "experience_years"]:
        sort_by = "fee"
    if order not in ["asc", "desc"]:
        order = "asc"
    reverse = (order == "desc")
    sorted_docs = sorted(filtered, key=lambda x: x[sort_by], reverse=reverse)
    
    # Paginate
    start = (page - 1) * limit
    end = start + limit
    total = len(sorted_docs)
    total_pages = math.ceil(total / limit)
    paginated = sorted_docs[start:end]
    
    return {
        "keyword_used": keyword,
        "sort_settings": {"sort_by": sort_by, "order": order},
        "pagination": {"total": total, "total_pages": total_pages, "page": page, "limit": limit},
        "doctors": paginated
    }



@app.get("/doctors")
def get_all_doctors():
    available_count = sum(1 for d in doctors if d["is_available"])
    return {
        "total": len(doctors),
        "available_count": available_count,
        "doctors": doctors
    }


@app.get("/doctors/{doctor_id}")
def get_doctor_by_id(doctor_id: int):
    for d in doctors:
        if d["id"] == doctor_id:
            return d
    return {"error": "Doctor not found"}

@app.get("/appointments/active")
def get_active_appointments():
    active = [a for a in appointments if a["status"] in ["scheduled", "confirmed"]]
    return active

@app.get("/appointments/by-doctor/{doctor_id}")
def get_appointments_by_doctor(doctor_id: int):
    doc_appts = [a for a in appointments if a["doctor_id"] == doctor_id]
    return doc_appts

@app.get("/appointments/search")
def search_appointments(patient_name: str = Query(..., min_length=1)):
    p_name = patient_name.lower()
    results = [a for a in appointments if p_name in a["patient_name"].lower()]
    return {"total_found": len(results), "appointments": results}

@app.get("/appointments/sort")
def sort_appointments(sort_by: str = Query("fee", description="Sort by fee or date"), order: str = Query("asc")):
    if sort_by not in ["fee", "date"]:
        sort_by = "fee"
    reverse = (order == "desc")
    # For dates to sort reliably as str, they should be yyyy-mm-dd or similar.
    # We will assume they are sortable.
    sorted_appts = sorted(appointments, key=lambda x: x.get("calculated_fee", 0) if sort_by == 'fee' else x.get('date', ''), reverse=reverse)
    return {"sort_by": sort_by, "order": order, "appointments": sorted_appts}

@app.get("/appointments/page")
def paginate_appointments(page: int = Query(1, ge=1), limit: int = Query(5, ge=1)):
    start = (page - 1) * limit
    end = start + limit
    total = len(appointments)
    total_pages = math.ceil(total / limit)
    return {
        "total": total,
        "total_pages": total_pages,
        "page": page,
        "limit": limit,
        "appointments": appointments[start:end]
    }


@app.get("/appointments")
def get_all_appointments():
    return {
        "total": len(appointments),
        "appointments": appointments
    }


#POST + Pydantic & Helpers

class AppointmentRequest(BaseModel):
    patient_name: str = Field(..., min_length=2)
    doctor_id: int = Field(..., gt=0)
    date: str = Field(..., min_length=8)
    reason: str = Field(..., min_length=5)
    appointment_type: str = Field(default="in-person")
    senior_citizen: bool = Field(default=False)


def find_doctor(doctor_id: int):
    for d in doctors:
        if d["id"] == doctor_id:
            return d
    return None

def calculate_fee(base_fee: int, appointment_type: str, senior_citizen: bool = False):
    if appointment_type.lower() == "video":
        fee = base_fee * 0.80
    elif appointment_type.lower() == "emergency":
        fee = base_fee * 1.50
    else:
        fee = base_fee
    
    original_fee = fee
    if senior_citizen:
        fee = fee * 0.85 # 15% discount
        
    return {"original_fee": original_fee, "final_fee": fee}


@app.post("/appointments")
def create_appointment(request: AppointmentRequest):
    global appt_counter
    doctor = find_doctor(request.doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
        
    if not doctor["is_available"]:
        raise HTTPException(status_code=400, detail="Doctor is currently unavailable")
        
    # Mark doctor unavailable (as per standard workflow rules)
    doctor["is_available"] = False
        
    fee_details = calculate_fee(doctor["fee"], request.appointment_type, request.senior_citizen)
    
    new_appointment = {
        "appointment_id": appt_counter,
        "patient_name": request.patient_name,
        "doctor_name": doctor["name"],
        "doctor_id": doctor["id"],
        "date": request.date,
        "reason": request.reason,
        "type": request.appointment_type,
        "original_fee": fee_details["original_fee"],
        "calculated_fee": fee_details["final_fee"],
        "senior_citizen": request.senior_citizen,
        "status": "scheduled"
    }
    appointments.append(new_appointment)
    appt_counter += 1
    
    return {"message": "Appointment booked successfully", "appointment": new_appointment}

#  CRUD Operations

class NewDoctor(BaseModel):
    name: str = Field(..., min_length=2)
    specialization: str = Field(..., min_length=2)
    fee: int = Field(..., gt=0)
    experience_years: int = Field(..., gt=0)
    is_available: bool = Field(default=True)

@app.post("/doctors", status_code=201)
def add_doctor(doctor_in: NewDoctor):
    # Check duplicate names
    for d in doctors:
        if d["name"].lower() == doctor_in.name.lower():
            raise HTTPException(status_code=400, detail="A doctor with this name already exists")
    
    new_id = max((d["id"] for d in doctors), default=0) + 1
    new_doc = {
        "id": new_id,
        "name": doctor_in.name,
        "specialization": doctor_in.specialization,
        "fee": doctor_in.fee,
        "experience_years": doctor_in.experience_years,
        "is_available": doctor_in.is_available
    }
    doctors.append(new_doc)
    return new_doc


@app.put("/doctors/{doctor_id}")
def update_doctor(doctor_id: int, fee: Optional[int] = None, is_available: Optional[bool] = None):
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
        
    if fee is not None:
        doctor["fee"] = fee
    if is_available is not None:
        doctor["is_available"] = is_available
        
    return doctor

@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int):
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
        
    # Check if doctor has "scheduled" appointments
    for appt in appointments:
        if appt["doctor_id"] == doctor_id and appt["status"] == "scheduled":
            raise HTTPException(status_code=400, detail="Cannot delete a doctor with active scheduled appointments")
            
    doctors.remove(doctor)
    return {"message": f"Doctor {doctor['name']} deleted successfully"}

# Multi-Step Workflows
@app.post("/appointments/{appointment_id}/confirm")
def confirm_appointment(appointment_id: int):
    for appt in appointments:
        if appt["appointment_id"] == appointment_id:
            appt["status"] = "confirmed"
            return appt
    raise HTTPException(status_code=404, detail="Appointment not found")

@app.post("/appointments/{appointment_id}/cancel")
def cancel_appointment(appointment_id: int):
    for appt in appointments:
        if appt["appointment_id"] == appointment_id:
            appt["status"] = "cancelled"
            # Mark doctor available again
            doc = find_doctor(appt["doctor_id"])
            if doc:
                doc["is_available"] = True
            return appt
    raise HTTPException(status_code=404, detail="Appointment not found")


@app.post("/appointments/{appointment_id}/complete")
def complete_appointment(appointment_id: int):
    for appt in appointments:
        if appt["appointment_id"] == appointment_id:
            appt["status"] = "completed"
            return appt
    raise HTTPException(status_code=404, detail="Appointment not found")
