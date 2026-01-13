import { useState, useEffect } from "react";
import { useAuth } from "@/hooks/useAuth";
import { Navbar } from "@/components/layout/Navbar";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
  CardFooter,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import { useToast } from "@/hooks/use-toast";
import {
  Pill,
  Search,
  ShoppingCart,
  FileText,
  Package,
  Plus,
  Minus,
  Trash2,
  AlertCircle,
} from "lucide-react";
import { PrescriptionList } from "@/components/pharmacy/PrescriptionList";
import { OrderTracking } from "@/components/pharmacy/OrderTracking";
import { CheckoutDialog } from "@/components/pharmacy/CheckoutDialog";
import { API_ENDPOINTS } from "@/api/config";
import { authService } from "@/api/authService";

export default function Pharmacy() {
  const { user } = useAuth();
  const { toast } = useToast();
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("all");
  const [cart, setCart] = useState([]);
  const [selectedPrescription, setSelectedPrescription] = useState(null);
  const [isCheckoutOpen, setIsCheckoutOpen] = useState(false);

  // State for data
  const [patient, setPatient] = useState(null);
  const [medicines, setMedicines] = useState([]);
  const [prescriptions, setPrescriptions] = useState([]);
  const [loadingMedicines, setLoadingMedicines] = useState(true);
  const [loadingPrescriptions, setLoadingPrescriptions] = useState(true);

  // Fetch patient info
  useEffect(() => {
    const fetchPatient = async () => {
      if (!user) return;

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
          setPatient(data);
        }
      } catch (error) {
        console.error("Error fetching patient:", error);
      }
    };

    fetchPatient();
  }, [user]);

  // Fetch medicines from backend
  useEffect(() => {
    const fetchMedicines = async () => {
      try {
        const response = await fetch(API_ENDPOINTS.pharmacy.medicines);
        if (response.ok) {
          const data = await response.json();
          setMedicines(data || []);
        }
      } catch (error) {
        console.error("Error fetching medicines:", error);
      } finally {
        setLoadingMedicines(false);
      }
    };

    fetchMedicines();
  }, []);

  // Fetch prescriptions for current patient
  useEffect(() => {
    const fetchPrescriptions = async () => {
      if (!patient) {
        setLoadingPrescriptions(false);
        return;
      }

      try {
        const token = authService.getToken();
        // Backend should have an endpoint for patient prescriptions
        const response = await fetch(
          `${API_ENDPOINTS.patients.get(patient.id)}/prescriptions`,
          {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json',
            },
          }
        );

        if (response.ok) {
          const data = await response.json();
          setPrescriptions(data || []);
        }
      } catch (error) {
        console.error("Error fetching prescriptions:", error);
      } finally {
        setLoadingPrescriptions(false);
      }
    };

    fetchPrescriptions();
  }, [patient]);

  // Get unique categories
  const categories = ["all", ...new Set(medicines.map((m) => m.category))];

  // Filter medicines
  const filteredMedicines = medicines.filter((medicine) => {
    const matchesSearch =
      medicine.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      medicine.generic_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
      medicine.manufacturer?.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory =
      selectedCategory === "all" || medicine.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  // Cart functions
  const addToCart = (medicine, quantity = 1) => {
    if (medicine.requires_prescription && !selectedPrescription) {
      toast({
        title: "Prescription Required",
        description:
          "Please select a valid prescription to order this medicine.",
        variant: "destructive",
      });
      return;
    }

    setCart((prev) => {
      const existing = prev.find((item) => item.medicine.id === medicine.id);
      if (existing) {
        return prev.map((item) =>
          item.medicine.id === medicine.id
            ? { ...item, quantity: item.quantity + quantity }
            : item
        );
      }
      return [...prev, { medicine, quantity }];
    });

    toast({
      title: "Added to Cart",
      description: `${medicine.name} added to your cart.`,
    });
  };

  const updateCartQuantity = (medicineId, quantity) => {
    if (quantity <= 0) {
      removeFromCart(medicineId);
      return;
    }

    setCart((prev) =>
      prev.map((item) =>
        item.medicine.id === medicineId ? { ...item, quantity } : item
      )
    );
  };

  const removeFromCart = (medicineId) => {
    setCart((prev) => prev.filter((item) => item.medicine.id !== medicineId));
  };

  const cartTotal = cart.reduce(
    (sum, item) => sum + item.medicine.price * item.quantity,
    0
  );
  const hasRxItems = cart.some((item) => item.medicine.requires_prescription);

  // Add prescription items to cart
  const addPrescriptionToCart = (prescription) => {
    setSelectedPrescription(prescription);
    prescription.prescription_items.forEach((item) => {
      const medicine = medicines.find((m) => m.id === item.medicine_id);
      if (medicine) {
        setCart((prev) => {
          const existing = prev.find((c) => c.medicine.id === medicine.id);
          if (!existing) {
            return [...prev, { medicine, quantity: item.quantity }];
          }
          return prev;
        });
      }
    });

    toast({
      title: "Prescription Added",
      description: "Medicines from prescription added to cart.",
    });
  };

  return (
    <div className="min-h-screen bg-background">
      <Navbar />

      <main className="container mx-auto px-4 py-8 pt-24">
        <div className="flex items-center gap-3 mb-8">
          <div className="w-12 h-12 rounded-xl bg-gradient-primary flex items-center justify-center">
            <Pill className="w-6 h-6 text-primary-foreground" />
          </div>
          <div>
            <h1 className="text-3xl font-bold">Pharmacy</h1>
            <p className="text-muted-foreground">Order medicines with delivery</p>
          </div>
        </div>

        <Tabs defaultValue="medicines" className="space-y-6">
          <TabsList className="grid w-full max-w-md grid-cols-3">
            <TabsTrigger value="medicines" className="gap-2">
              <Pill className="w-4 h-4" />
              Medicines
            </TabsTrigger>
            <TabsTrigger value="prescriptions" className="gap-2">
              <FileText className="w-4 h-4" />
              Prescriptions
            </TabsTrigger>
            <TabsTrigger value="orders" className="gap-2">
              <Package className="w-4 h-4" />
              Orders
            </TabsTrigger>
          </TabsList>

          {/* Medicines Tab */}
          <TabsContent value="medicines" className="space-y-6">
            <div className="grid lg:grid-cols-4 gap-6">
              {/* Main Content */}
              <div className="lg:col-span-3 space-y-6">
                {/* Search and Filters */}
                <div className="flex flex-col sm:flex-row gap-4">
                  <div className="relative flex-1">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                    <Input
                      placeholder="Search medicines..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="pl-10"
                    />
                  </div>
                  <ScrollArea className="w-full sm:w-auto">
                    <div className="flex gap-2 pb-2">
                      {categories.map((cat) => (
                        <Button
                          key={cat}
                          variant={selectedCategory === cat ? "default" : "outline"}
                          size="sm"
                          onClick={() => setSelectedCategory(cat)}
                          className="capitalize whitespace-nowrap"
                        >
                          {cat}
                        </Button>
                      ))}
                    </div>
                  </ScrollArea>
                </div>

                {/* Selected Prescription Banner */}
                {selectedPrescription && (
                  <Card className="border-primary/50 bg-primary/5">
                    <CardContent className="py-3 flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <FileText className="w-5 h-5 text-primary" />
                        <div>
                          <p className="font-medium">Prescription Selected</p>
                          <p className="text-sm text-muted-foreground">
                            By Dr. {selectedPrescription.doctor?.name} • Valid until{" "}
                            {new Date(
                              selectedPrescription.valid_until
                            ).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => setSelectedPrescription(null)}
                      >
                        Clear
                      </Button>
                    </CardContent>
                  </Card>
                )}

                {/* Medicines Grid */}
                <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {loadingMedicines ? (
                    Array.from({ length: 6 }).map((_, i) => (
                      <Card key={i} className="animate-pulse">
                        <CardContent className="p-4">
                          <div className="h-6 bg-muted rounded mb-2" />
                          <div className="h-4 bg-muted rounded w-2/3 mb-4" />
                          <div className="h-8 bg-muted rounded" />
                        </CardContent>
                      </Card>
                    ))
                  ) : filteredMedicines.length === 0 ? (
                    <div className="col-span-full text-center py-12">
                      <Pill className="w-12 h-12 mx-auto text-muted-foreground mb-4" />
                      <p className="text-muted-foreground">No medicines found</p>
                    </div>
                  ) : (
                    filteredMedicines.map((medicine) => (
                      <Card
                        key={medicine.id}
                        className="hover:shadow-md transition-shadow"
                      >
                        <CardHeader className="pb-2">
                          <div className="flex items-start justify-between gap-2">
                            <div>
                              <CardTitle className="text-base">
                                {medicine.name}
                              </CardTitle>
                              {medicine.generic_name && (
                                <CardDescription className="text-xs">
                                  {medicine.generic_name}
                                </CardDescription>
                              )}
                            </div>
                            {medicine.requires_prescription && (
                              <Badge variant="secondary" className="text-xs">
                                Rx
                              </Badge>
                            )}
                          </div>
                        </CardHeader>
                        <CardContent className="pb-2">
                          <p className="text-xs text-muted-foreground mb-1">
                            {medicine.manufacturer} • {medicine.category}
                          </p>
                          {medicine.description && (
                            <p className="text-xs text-muted-foreground line-clamp-2">
                              {medicine.description}
                            </p>
                          )}
                        </CardContent>
                        <CardFooter className="flex items-center justify-between pt-2">
                          <span className="font-semibold text-primary">
                            ₹{medicine.price.toFixed(2)}
                          </span>
                          <Button
                            size="sm"
                            onClick={() => addToCart(medicine)}
                            disabled={medicine.stock_quantity === 0}
                          >
                            <Plus className="w-4 h-4 mr-1" />
                            Add
                          </Button>
                        </CardFooter>
                      </Card>
                    ))
                  )}
                </div>
              </div>

              {/* Cart Sidebar */}
              <div className="lg:col-span-1">
                <Card className="sticky top-24">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <ShoppingCart className="w-5 h-5" />
                      Cart ({cart.length})
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {cart.length === 0 ? (
                      <div className="text-center py-8">
                        <ShoppingCart className="w-10 h-10 mx-auto text-muted-foreground mb-2" />
                        <p className="text-sm text-muted-foreground">
                          Your cart is empty
                        </p>
                      </div>
                    ) : (
                      <ScrollArea className="h-[300px] pr-4">
                        <div className="space-y-4">
                          {cart.map((item) => (
                            <div key={item.medicine.id} className="flex gap-3">
                              <div className="flex-1 min-w-0">
                                <p className="font-medium text-sm truncate">
                                  {item.medicine.name}
                                </p>
                                <p className="text-xs text-muted-foreground">
                                  ₹{item.medicine.price.toFixed(2)} each
                                </p>
                              </div>
                              <div className="flex items-center gap-1">
                                <Button
                                  size="icon"
                                  variant="outline"
                                  className="h-7 w-7"
                                  onClick={() =>
                                    updateCartQuantity(
                                      item.medicine.id,
                                      item.quantity - 1
                                    )
                                  }
                                >
                                  <Minus className="w-3 h-3" />
                                </Button>
                                <span className="w-6 text-center text-sm">
                                  {item.quantity}
                                </span>
                                <Button
                                  size="icon"
                                  variant="outline"
                                  className="h-7 w-7"
                                  onClick={() =>
                                    updateCartQuantity(
                                      item.medicine.id,
                                      item.quantity + 1
                                    )
                                  }
                                >
                                  <Plus className="w-3 h-3" />
                                </Button>
                                <Button
                                  size="icon"
                                  variant="ghost"
                                  className="h-7 w-7 text-destructive"
                                  onClick={() => removeFromCart(item.medicine.id)}
                                >
                                  <Trash2 className="w-3 h-3" />
                                </Button>
                              </div>
                            </div>
                          ))}
                        </div>
                      </ScrollArea>
                    )}
                  </CardContent>
                  {cart.length > 0 && (
                    <>
                      <Separator />
                      <CardFooter className="flex-col gap-4 pt-4">
                        {hasRxItems && !selectedPrescription && (
                          <div className="flex items-start gap-2 p-3 bg-destructive/10 rounded-lg w-full">
                            <AlertCircle className="w-4 h-4 text-destructive shrink-0 mt-0.5" />
                            <p className="text-xs text-destructive">
                              Please select a prescription for prescription-only
                              medicines
                            </p>
                          </div>
                        )}
                        <div className="flex justify-between w-full">
                          <span className="text-muted-foreground">Subtotal</span>
                          <span className="font-semibold">
                            ₹{cartTotal.toFixed(2)}
                          </span>
                        </div>
                        <Button
                          className="w-full"
                          onClick={() => setIsCheckoutOpen(true)}
                          disabled={
                            !patient || (hasRxItems && !selectedPrescription)
                          }
                        >
                          Checkout
                        </Button>
                        {!patient && (
                          <p className="text-xs text-center text-muted-foreground">
                            Please register as a patient to place orders
                          </p>
                        )}
                      </CardFooter>
                    </>
                  )}
                </Card>
              </div>
            </div>
          </TabsContent>

          {/* Prescriptions Tab */}
          <TabsContent value="prescriptions">
            <PrescriptionList
              prescriptions={prescriptions}
              loading={loadingPrescriptions}
              onAddToCart={addPrescriptionToCart}
            />
          </TabsContent>

          {/* Orders Tab */}
          <TabsContent value="orders">
            <OrderTracking patientId={patient?.id} />
          </TabsContent>
        </Tabs>
      </main>

      {/* Checkout Dialog */}
      <CheckoutDialog
        open={isCheckoutOpen}
        onOpenChange={setIsCheckoutOpen}
        cart={cart}
        patient={patient}
        prescriptionId={selectedPrescription?.id}
        onSuccess={() => {
          setCart([]);
          setSelectedPrescription(null);
        }}
      />
    </div>
  );
}
