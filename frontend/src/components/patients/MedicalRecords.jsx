import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { toast } from "@/hooks/use-toast";
import { FileText, Calendar, FolderOpen, FlaskConical, Scan, Heart, Brain, File, Download, Printer } from "lucide-react";
import { format } from "date-fns";
import { API_ENDPOINTS } from "@/api/config";
import { getToken } from "@/api/authService";

const recordTypes = [
  { value: "lab_report", label: "Lab Report", icon: FlaskConical },
  { value: "scan", label: "Scan/X-Ray", icon: Scan },
  { value: "prescription", label: "Prescription", icon: FileText },
  { value: "ecg", label: "ECG/Heart", icon: Heart },
  { value: "mri", label: "MRI/CT Scan", icon: Brain },
  { value: "other", label: "Other", icon: File },
];

export function MedicalRecords({ patientId }) {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (patientId) {
      fetchRecords();
    }
  }, [patientId]);

  const fetchRecords = async () => {
    setLoading(true);
    try {
      const token = getToken();
      const response = await fetch(
        `${API_ENDPOINTS.patients.medicalRecords}?patient_id=${patientId}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (response.ok) {
        const data = await response.json();
        setRecords(data);
      }
    } catch (error) {
      console.error("Error fetching records:", error);
      toast({
        title: "Error",
        description: "Failed to load medical records",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  const getRecordTypeInfo = (type) => {
    return recordTypes.find((t) => t.value === type) || recordTypes[recordTypes.length - 1];
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return "Unknown size";
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const handleDownload = (record) => {
    if (record.file_url) {
      window.open(record.file_url, "_blank");
    } else {
      toast({
        title: "Not Available",
        description: "File download not available",
        variant: "destructive",
      });
    }
  };

  if (loading) {
    return (
      <div className="space-y-4">
        {[1, 2, 3].map((i) => (
          <Card key={i} className="animate-pulse">
            <CardContent className="pt-6">
              <div className="h-16 bg-muted rounded" />
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h3 className="text-lg font-semibold">Medical Records</h3>
        <p className="text-sm text-muted-foreground">
          View your lab reports, scans, and other medical documents
        </p>
      </div>

      {/* Records List */}
      {records.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <FolderOpen className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
            <p className="text-lg font-medium">No medical records yet</p>
            <p className="text-muted-foreground">
              Your medical records will appear here once uploaded by your doctor
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4">
          {records.map((record) => {
            const typeInfo = getRecordTypeInfo(record.record_type);

            return (
              <Card
                key={record.id}
                className="hover:border-primary/50 transition-colors"
              >
                <CardContent className="pt-6">
                  <div className="flex items-start gap-4">
                    <div className="p-3 rounded-xl bg-primary/10 shrink-0">
                      <typeInfo.icon className="w-6 h-6 text-primary" />
                    </div>

                    <div className="flex-1 min-w-0">
                      <div className="flex items-start justify-between gap-4">
                        <div>
                          <h4 className="font-semibold truncate">{record.title}</h4>
                          <div className="flex items-center gap-2 mt-1">
                            <Badge variant="secondary" className="text-xs">
                              {typeInfo.label}
                            </Badge>
                            {record.file_size && (
                              <span className="text-xs text-muted-foreground">
                                {formatFileSize(record.file_size)}
                              </span>
                            )}
                          </div>
                        </div>

                        {record.file_url && (
                          <div className="flex items-center gap-2 shrink-0">
                            <Button
                              variant="outline"
                              size="icon"
                              onClick={() => handleDownload(record)}
                              title="Download"
                            >
                              <Download className="w-4 h-4" />
                            </Button>
                            <Button
                              variant="outline"
                              size="icon"
                              onClick={() => window.print()}
                              title="Print"
                            >
                              <Printer className="w-4 h-4" />
                            </Button>
                          </div>
                        )}
                      </div>

                      {record.description && (
                        <p className="text-sm text-muted-foreground mt-2 line-clamp-2">
                          {record.description}
                        </p>
                      )}

                      <div className="flex items-center gap-4 mt-3 text-xs text-muted-foreground">
                        {record.record_date && (
                          <span className="flex items-center gap-1">
                            <Calendar className="w-3 h-3" />
                            Record: {format(new Date(record.record_date), "MMM d, yyyy")}
                          </span>
                        )}
                        {record.uploaded_at && (
                          <span className="flex items-center gap-1">
                            <FileText className="w-3 h-3" />
                            Uploaded: {format(new Date(record.uploaded_at), "MMM d, yyyy")}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
