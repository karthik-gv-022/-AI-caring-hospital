import { useState, useEffect } from "react";
import { Navbar } from "@/components/layout/Navbar";
import { StatsCard } from "@/components/dashboard/StatsCard";
import { QueueDisplay } from "@/components/dashboard/QueueDisplay";
import { DoctorCard } from "@/components/dashboard/DoctorCard";
import { AIRecommendation } from "@/components/dashboard/AIRecommendation";
import { ChatbotWidget } from "@/components/chatbot/ChatbotWidget";
import { Users, Stethoscope, Calendar, Clock, Activity, ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Link } from "react-router-dom";
import { useAuth } from "@/hooks/useAuth";
import { API_ENDPOINTS } from "@/api/config";
import { authService } from "@/api/authService";

const Index = () => {
  const { user } = useAuth();
  const [patientId, setPatientId] = useState();
  const [doctors, setDoctors] = useState([]);
  const [stats, setStats] = useState({
    totalPatients: 0,
    activeDoctors: 0,
    appointments: 0,
    avgWaitTime: 24,
  });

  // Fetch patient ID from backend
  useEffect(() => {
    const fetchPatientId = async () => {
      if (!user) {
        setPatientId(undefined);
        return;
      }

      try {
        const token = authService.getToken();
        const response = await fetch(API_ENDPOINTS.patients.profile, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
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

    fetchPatientId();
  }, [user]);

  // Fetch dashboard data from backend
  useEffect(() => {
    const fetchData = async () => {
      try {
        // Fetch top doctors
        const doctorsResponse = await fetch(`${API_ENDPOINTS.doctors.list}?limit=4`);
        if (doctorsResponse.ok) {
          const doctorsData = await doctorsResponse.json();
          setDoctors(doctorsData || []);
        }

        // Note: Stats would come from a backend dashboard API endpoint
        // For now, using mock data until backend implements stats endpoint
        setStats({
          totalPatients: 1247,
          activeDoctors: 32,
          appointments: 156,
          avgWaitTime: 24,
        });
      } catch (error) {
        console.error("Error fetching dashboard data:", error);
      }
    };

    fetchData();
  }, []);

  const statsData = [
    {
      title: "Total Patients Today",
      value: stats.totalPatients.toString(),
      change: "Registered patients",
      changeType: "neutral",
      icon: Users,
    },
    {
      title: "Active Doctors",
      value: stats.activeDoctors.toString(),
      change: "Currently available",
      changeType: "positive",
      icon: Stethoscope,
    },
    {
      title: "Appointments",
      value: stats.appointments.toString(),
      change: "Total scheduled",
      changeType: "neutral",
      icon: Calendar,
    },
    {
      title: "Avg. Wait Time",
      value: `${stats.avgWaitTime} min`,
      change: "Current estimate",
      changeType: "neutral",
      icon: Clock,
    },
  ];

  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      <main className="pt-20 pb-12">
        {/* Hero Section */}
        <section className="relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-hero opacity-5" />
          <div className="absolute top-20 left-10 w-72 h-72 bg-primary/10 rounded-full blur-3xl animate-pulse-slow" />
          <div className="absolute bottom-0 right-10 w-96 h-96 bg-info/10 rounded-full blur-3xl animate-pulse-slow" />

          <div className="container mx-auto px-4 py-12 relative">
            <div className="max-w-3xl">
              <div className="flex items-center gap-2 mb-4">
                <Activity className="w-5 h-5 text-primary" />
                <span className="text-sm font-medium text-primary">
                  AI-Powered Healthcare
                </span>
              </div>
              <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold mb-4 tracking-tight">
                Smart Hospital{" "}
                <span className="text-gradient">Management</span> System
              </h1>
              <p className="text-lg text-muted-foreground mb-8 max-w-2xl">
                Streamline patient registration, optimize doctor allocation with AI,
                and reduce wait times with intelligent queue management.
              </p>
              <div className="flex flex-wrap gap-4">
                <Link to="/patients">
                  <Button variant="hero" size="xl" className="gap-2">
                    Register Patient
                    <ArrowRight className="w-5 h-5" />
                  </Button>
                </Link>
                <Link to="/doctors">
                  <Button variant="outline" size="xl">
                    View Doctors
                  </Button>
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* Stats Section */}
        <section className="container mx-auto px-4 py-8">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {statsData.map((stat, index) => (
              <StatsCard key={stat.title} {...stat} delay={index * 100} />
            ))}
          </div>
        </section>

        {/* Main Content */}
        <section className="container mx-auto px-4 py-8">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Queue Display */}
            <div className="lg:col-span-2">
              <QueueDisplay />
            </div>

            {/* AI Recommendation */}
            <div>
              <AIRecommendation />
            </div>
          </div>
        </section>

        {/* Available Doctors */}
        <section className="container mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold">Available Doctors</h2>
            <Link to="/doctors">
              <Button variant="outline" className="gap-2">
                View All
                <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {doctors.map((doctor, index) => (
              <DoctorCard key={doctor.id} doctor={doctor} delay={index * 100} />
            ))}
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-border bg-card/50">
        <div className="container mx-auto px-4 py-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <Activity className="w-5 h-5 text-primary" />
              <span className="font-semibold">Caring Hospital Hub</span>
            </div>
            <p className="text-sm text-muted-foreground">
              © 2026 Caring Hospital Hub. Powered by AI for better healthcare.
            </p>
          </div>
        </div>
      </footer>

      {/* AI Chatbot */}
      <ChatbotWidget patientId={patientId} />
    </div>
  );
};

export default Index;
