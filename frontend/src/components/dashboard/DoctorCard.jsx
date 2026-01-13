import { useState, useEffect } from "react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Star, Clock, Calendar, Loader2 } from "lucide-react";
import { BookAppointmentDialog } from "@/components/appointments/BookAppointmentDialog";
import { API_ENDPOINTS } from "@/api/config";
import { getToken } from "@/api/authService";

export function DoctorCard({ doctor, delay = 0 }) {
  const initials = doctor.name
    .split(" ")
    .map((n) => n[0])
    .join("")
    .slice(0, 2);

  return (
    <Card
      className="p-5 bg-gradient-card border-border/50 hover:shadow-lg hover:border-primary/20 transition-all duration-300 animate-slide-up"
      style={{ animationDelay: `${delay}ms` }}
    >
      <div className="flex items-start gap-4">
        <Avatar className="w-14 h-14 border-2 border-primary/20">
          <AvatarFallback className="bg-accent text-accent-foreground font-semibold">
            {initials}
          </AvatarFallback>
        </Avatar>

        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2">
            <h4 className="font-semibold truncate">{doctor.name}</h4>
            <Badge
              variant="outline"
              className={
                doctor.is_available
                  ? "bg-success/10 text-success border-success/20"
                  : "bg-muted text-muted-foreground"
              }
            >
              {doctor.is_available ? "Available" : "Busy"}
            </Badge>
          </div>

          <p className="text-sm text-muted-foreground">{doctor.specialty}</p>

          <div className="flex items-center gap-4 mt-3">
            <div className="flex items-center gap-1">
              <Star className="w-4 h-4 fill-warning text-warning" />
              <span className="text-sm font-medium">{doctor.rating || "N/A"}</span>
            </div>
            {doctor.available_slots && (
              <div className="flex items-center gap-1 text-sm text-muted-foreground">
                <Calendar className="w-4 h-4" />
                <span>{doctor.available_slots} slots</span>
              </div>
            )}
            {doctor.next_available && (
              <div className="flex items-center gap-1 text-sm text-muted-foreground">
                <Clock className="w-4 h-4" />
                <span>{doctor.next_available}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      <BookAppointmentDialog
        preselectedDoctorId={doctor.id}
        trigger={
          <Button
            variant="outline"
            className="w-full mt-4"
            disabled={!doctor.is_available}
          >
            Book Appointment
          </Button>
        }
      />
    </Card>
  );
}

export function DoctorsList() {
  const [doctors, setDoctors] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDoctors();
  }, []);

  const fetchDoctors = async () => {
    try {
      const token = getToken();
      const response = await fetch(API_ENDPOINTS.doctors.list, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        // Sort by rating if available
        const sortedDoctors = data.sort((a, b) => (b.rating || 0) - (a.rating || 0));
        setDoctors(sortedDoctors);
      }
    } catch (error) {
      console.error("Error fetching doctors:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {doctors.slice(0, 4).map((doctor, index) => (
        <DoctorCard key={doctor.id} doctor={doctor} delay={index * 100} />
      ))}
    </div>
  );
}
