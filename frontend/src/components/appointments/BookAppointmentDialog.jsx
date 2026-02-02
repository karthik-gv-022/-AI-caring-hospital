import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/use-toast";
import { Calendar, Stethoscope } from "lucide-react";
import { DoctorAvailabilityCalendar } from "./DoctorAvailabilityCalendar";
import { API_ENDPOINTS } from "@/api/config";
import { authService } from "@/api/authService";

export function BookAppointmentDialog({
  open: controlledOpen,
  onOpenChange: controlledOnOpenChange,
  onSuccess,
  trigger,
  preselectedDoctorId,
} = {}) {
  const [internalOpen, setInternalOpen] = useState(false);
  const open = controlledOpen !== undefined ? controlledOpen : internalOpen;
  const onOpenChange = controlledOnOpenChange || setInternalOpen;

  const { user } = useAuth();
  const { toast } = useToast();
  const [doctors, setDoctors] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  
  // Authenticated patient fields
  const [patientId, setPatientId] = useState(null);
  
  // Unauthenticated patient fields
  const [guestName, setGuestName] = useState("");
  const [guestEmail, setGuestEmail] = useState("");
  const [guestPhone, setGuestPhone] = useState("");
  
  const [selectedDoctor, setSelectedDoctor] = useState(preselectedDoctorId || "");
  const [selectedDate, setSelectedDate] = useState("");
  const [selectedTime, setSelectedTime] = useState("");
  const [symptoms, setSymptoms] = useState("");
  const [notes, setNotes] = useState("");

  useEffect(() => {
    if (preselectedDoctorId) {
      setSelectedDoctor(preselectedDoctorId);
    }
  }, [preselectedDoctorId]);

  useEffect(() => {
    if (open) {
      setIsAuthenticated(!!user);
      fetchDoctors();
      if (user) {
        fetchPatientId();
      }
    }
  }, [open, user]);

  const fetchDoctors = async () => {
    try {
      const token = authService.getToken();
      const response = await fetch(API_ENDPOINTS.doctors.list, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });
      if (response.ok) {
        const data = await response.json();
        // Filter available doctors and sort by name
        const availableDoctors = data.filter((doctor) => doctor.is_available);
        setDoctors(availableDoctors);
      }
    } catch (error) {
      console.error("Error fetching doctors:", error);
    }
  };

  const fetchPatientId = async () => {
    if (!user) return;
    try {
      const token = authService.getToken();
      const response = await fetch(API_ENDPOINTS.patients.profile, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });
      if (response.ok) {
        const data = await response.json();
        setPatientId(data.id);
      }
    } catch (error) {
      console.error("Error fetching patient ID:", error);
    }
  };

  const handleSubmit = async () => {
    if (!selectedDoctor || !selectedDate || !selectedTime) {
      toast({
        title: "Missing Information",
        description: "Please select a doctor, date, and time",
        variant: "destructive",
      });
      return;
    }

    // For authenticated users
    if (isAuthenticated && !patientId) {
      toast({
        title: "Patient Registration Required",
        description: "Please register as a patient first",
        variant: "destructive",
      });
      return;
    }

    // For unauthenticated users
    if (!isAuthenticated && (!guestName || !guestPhone)) {
      toast({
        title: "Missing Information",
        description: "Please enter your name and phone number",
        variant: "destructive",
      });
      return;
    }

    setLoading(true);
    try {
      const body = {
        doctor_id: selectedDoctor,
        scheduled_date: selectedDate,
        scheduled_time: selectedTime,
        symptoms: symptoms.trim() || null,
      };

      // Add authenticated patient data
      if (isAuthenticated) {
        body.patient_id = patientId;
      } else {
        // Add unauthenticated patient data
        body.patient_name = guestName;
        body.patient_email = guestEmail || null;
        body.patient_phone = guestPhone;
      }

      const headers = {
        "Content-Type": "application/json",
      };

      // Only add auth token if user is authenticated
      if (isAuthenticated) {
        const token = authService.getToken();
        if (token) headers["Authorization"] = `Bearer ${token}`;
      }

      const response = await fetch(API_ENDPOINTS.appointments.create, {
        method: "POST",
        headers,
        body: JSON.stringify(body),
      });

      if (response.ok) {
        toast({
          title: "Appointment Booked!",
          description: isAuthenticated 
            ? "Your appointment has been scheduled successfully."
            : "Your appointment has been booked. Check your email for confirmation.",
        });

        // Reset form
        setSelectedDoctor(preselectedDoctorId || "");
        setSelectedDate("");
        setSelectedTime("");
        setSymptoms("");
        setNotes("");
        setGuestName("");
        setGuestEmail("");
        setGuestPhone("");
        onOpenChange(false);
        onSuccess?.();
      } else {
        const errorData = await response.json();
        toast({
          title: "Error",
          description: errorData.detail || "Failed to book appointment. Please try again.",
          variant: "destructive",
        });
      }
    } catch (error) {
      console.error("Error booking appointment:", error);
      toast({
        title: "Error",
        description: "Failed to book appointment. Please try again.",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  // Get minimum date (today)
  const today = new Date().toISOString().split("T")[0];

  const defaultTrigger = (
    <Button variant="hero" className="gap-2">
      <Calendar className="w-4 h-4" />
      Book Appointment
    </Button>
  );

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogTrigger asChild>
        {trigger !== undefined ? trigger : defaultTrigger}
      </DialogTrigger>
      <DialogContent className="sm:max-w-[500px]">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Calendar className="w-5 h-5 text-primary" />
            Book Appointment
          </DialogTitle>
          <DialogDescription>
            Schedule an appointment with one of our available doctors.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4 py-4">
          {/* Unauthenticated Patient Info */}
          {!isAuthenticated && (
            <div className="space-y-2 p-3 bg-blue-50 rounded-lg border border-blue-200">
              <p className="text-sm font-medium text-blue-900">Guest Booking Information</p>
              <div className="space-y-2">
                <div>
                  <Label>Full Name *</Label>
                  <Input
                    value={guestName}
                    onChange={(e) => setGuestName(e.target.value)}
                    placeholder="Your full name"
                  />
                </div>
                <div>
                  <Label>Phone Number *</Label>
                  <Input
                    value={guestPhone}
                    onChange={(e) => setGuestPhone(e.target.value)}
                    placeholder="Your phone number"
                    type="tel"
                  />
                </div>
                <div>
                  <Label>Email (Optional)</Label>
                  <Input
                    value={guestEmail}
                    onChange={(e) => setGuestEmail(e.target.value)}
                    placeholder="your.email@example.com"
                    type="email"
                  />
                </div>
              </div>
            </div>
          )}

          {/* Doctor Selection */}
          <div className="space-y-2">
            <Label className="flex items-center gap-2">
              <Stethoscope className="w-4 h-4" />
              Select Doctor
            </Label>
            <Select value={selectedDoctor} onValueChange={setSelectedDoctor}>
              <SelectTrigger>
                <SelectValue placeholder="Choose a doctor" />
              </SelectTrigger>
              <SelectContent>
                {doctors.map((doctor) => (
                  <SelectItem key={doctor.id} value={doctor.id}>
                    <div className="flex flex-col">
                      <span className="font-medium">{doctor.name}</span>
                      <span className="text-sm text-muted-foreground">
                        {doctor.specialty}
                      </span>
                    </div>
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Availability Calendar */}
          {selectedDoctor && (
            <DoctorAvailabilityCalendar
              doctorId={selectedDoctor}
              doctorName={doctors.find((d) => d.id === selectedDoctor)?.name}
              selectedDate={selectedDate}
              selectedTime={selectedTime}
              onSlotSelect={(date, time) => {
                setSelectedDate(date);
                setSelectedTime(time);
              }}
            />
          )}

          {/* Symptoms */}
          <div className="space-y-2">
            <Label>Symptoms (Optional)</Label>
            <Textarea
              placeholder="Describe your symptoms..."
              value={symptoms}
              onChange={(e) => setSymptoms(e.target.value)}
              rows={2}
            />
          </div>

          {/* Notes */}
          <div className="space-y-2">
            <Label>Additional Notes (Optional)</Label>
            <Input
              placeholder="Any additional information..."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            variant="hero"
            onClick={handleSubmit}
            disabled={loading || !selectedDate || !selectedTime}
          >
            {loading ? "Booking..." : "Book Appointment"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
