import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Landmark } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { locationService } from "../services/locationService";
import { registerSchema } from "../validations/schemas";
import { Button } from "../components/ui/Button";

export function RegisterPage() {
  const { register: registerUser } = useAuth();
  const { toast } = useToast();
  const navigate = useNavigate();
  const [municipalities, setMunicipalities] = useState([]);
  const [wards, setWards] = useState([]);
  const [serverError, setServerError] = useState("");

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      full_name: "",
      email: "",
      phone_number: "",
      password: "",
      confirm_password: "",
      address: "",
      municipality: "",
      ward: "",
    },
  });

  const selectedMunicipality = watch("municipality");

  useEffect(() => {
    locationService
      .municipalities()
      .then((res) => setMunicipalities(res.results || res))
      .catch(() => {});
  }, []);

  useEffect(() => {
    setValue("ward", "");
    if (!selectedMunicipality) {
      setWards([]);
      return;
    }
    locationService
      .wards({ municipality: selectedMunicipality })
      .then((res) => setWards(res.results || res))
      .catch(() => {});
  }, [selectedMunicipality, setValue]);

  const onSubmit = async (values) => {
    setServerError("");
    try {
      await registerUser({
        ...values,
        municipality: Number(values.municipality),
        ward: Number(values.ward),
      });
      toast.success("Account created successfully. Welcome to CivicConnect!");
      navigate("/dashboard");
    } catch (err) {
      setServerError(extractApiError(err, "Registration failed. Please check your details."));
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-100 px-4 py-10">
      <div className="w-full max-w-xl rounded-lg border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-6 flex items-center gap-3">
          <div className="rounded-lg bg-civic-navy p-2.5 text-white">
            <Landmark className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900">Citizen Registration</h1>
            <p className="text-xs text-slate-500">Create your CivicConnect portal account</p>
          </div>
        </div>

        {serverError && (
          <div
            role="alert"
            className="mb-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800"
          >
            {serverError}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 gap-4 sm:grid-cols-2" noValidate>
          <div className="sm:col-span-2">
            <label htmlFor="full_name" className="block text-xs font-medium text-slate-700">
              Full Name
            </label>
            <input
              id="full_name"
              {...register("full_name")}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
            />
            {errors.full_name && <p className="mt-1 text-xs text-red-600">{errors.full_name.message}</p>}
          </div>

          <div>
            <label htmlFor="email" className="block text-xs font-medium text-slate-700">
              Email Address
            </label>
            <input
              id="email"
              type="email"
              {...register("email")}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
            />
            {errors.email && <p className="mt-1 text-xs text-red-600">{errors.email.message}</p>}
          </div>

          <div>
            <label htmlFor="phone_number" className="block text-xs font-medium text-slate-700">
              Mobile Number
            </label>
            <input
              id="phone_number"
              {...register("phone_number")}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
            />
            {errors.phone_number && (
              <p className="mt-1 text-xs text-red-600">{errors.phone_number.message}</p>
            )}
          </div>

          <div>
            <label htmlFor="municipality" className="block text-xs font-medium text-slate-700">
              Municipality
            </label>
            <select
              id="municipality"
              {...register("municipality")}
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
            >
              <option value="">Select Municipality</option>
              {municipalities.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
            {errors.municipality && (
              <p className="mt-1 text-xs text-red-600">{errors.municipality.message}</p>
            )}
          </div>

          <div>
            <label htmlFor="ward" className="block text-xs font-medium text-slate-700">
              Ward
            </label>
            <select
              id="ward"
              {...register("ward")}
              disabled={!selectedMunicipality}
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none disabled:bg-slate-100"
            >
              <option value="">Select Ward</option>
              {wards.map((w) => (
                <option key={w.id} value={w.id}>
                  Ward {w.ward_number} - {w.name}
                </option>
              ))}
            </select>
            {errors.ward && <p className="mt-1 text-xs text-red-600">{errors.ward.message}</p>}
          </div>

          <div className="sm:col-span-2">
            <label htmlFor="address" className="block text-xs font-medium text-slate-700">
              Residential Address
            </label>
            <textarea
              id="address"
              rows={2}
              {...register("address")}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
            />
            {errors.address && <p className="mt-1 text-xs text-red-600">{errors.address.message}</p>}
          </div>

          <div>
            <label htmlFor="password" className="block text-xs font-medium text-slate-700">
              Password
            </label>
            <input
              id="password"
              type="password"
              {...register("password")}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
            />
            {errors.password && <p className="mt-1 text-xs text-red-600">{errors.password.message}</p>}
          </div>

          <div>
            <label htmlFor="confirm_password" className="block text-xs font-medium text-slate-700">
              Confirm Password
            </label>
            <input
              id="confirm_password"
              type="password"
              {...register("confirm_password")}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
            />
            {errors.confirm_password && (
              <p className="mt-1 text-xs text-red-600">{errors.confirm_password.message}</p>
            )}
          </div>

          <div className="sm:col-span-2 pt-2">
            <Button type="submit" className="w-full" loading={isSubmitting}>
              Create Citizen Account
            </Button>
          </div>
        </form>

        <p className="mt-5 text-center text-xs text-slate-600">
          Already registered?{" "}
          <Link to="/login" className="font-semibold text-civic-navy hover:underline">
            Sign in here
          </Link>
        </p>
      </div>
    </div>
  );
}
