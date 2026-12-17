import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Please enter a valid email address."),
  password: z.string().min(1, "Password is required."),
});

export const registerSchema = z
  .object({
    full_name: z.string().min(2, "Full name must be at least 2 characters."),
    email: z.string().email("Please enter a valid email address."),
    phone_number: z.string().min(8, "Please enter a valid mobile number."),
    password: z.string().min(8, "Password must be at least 8 characters."),
    confirm_password: z.string().min(8, "Please confirm your password."),
    address: z.string().min(5, "Address is required."),
    municipality: z.string().min(1, "Please select a municipality."),
    ward: z.string().min(1, "Please select a ward."),
  })
  .refine((data) => data.password === data.confirm_password, {
    message: "Passwords do not match.",
    path: ["confirm_password"],
  });

export const complaintSchema = z.object({
  title: z.string().min(5, "Title must be at least 5 characters.").max(200),
  description: z.string().min(15, "Please provide a detailed description (min 15 chars)."),
  category: z.string().min(1, "Category is required."),
  subcategory: z.string().optional(),
  municipality: z.string().min(1, "Municipality is required."),
  ward: z.string().min(1, "Ward is required."),
  exact_location: z.string().min(3, "Exact location is required."),
  address: z.string().min(5, "Address is required."),
  priority: z.enum(["LOW", "MEDIUM", "HIGH", "CRITICAL"]).default("MEDIUM"),
  preferred_contact_method: z.enum(["EMAIL", "SMS", "IN_APP"]).default("EMAIL"),
  latitude: z.union([z.number(), z.string()]).optional().nullable(),
  longitude: z.union([z.number(), z.string()]).optional().nullable(),
});

export const feedbackSchema = z.object({
  resolution_rating: z.coerce.number().min(1).max(5),
  satisfaction_rating: z.coerce.number().min(1).max(5),
  officer_professionalism_rating: z.coerce.number().min(1).max(5),
  resolution_quality: z.enum(["EXCELLENT", "GOOD", "AVERAGE", "POOR"]),
  comments: z.string().optional(),
  is_disputed: z.boolean().default(false),
  dispute_reason: z.string().optional(),
});
