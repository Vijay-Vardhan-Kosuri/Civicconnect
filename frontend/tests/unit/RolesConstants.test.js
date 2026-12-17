import { describe, it, expect } from "vitest";
import { ROLES, ROLE_LABELS, ADMIN_ROLES } from "../../src/constants/roles";

describe("Role constants", () => {
  it("defines all 6 RBAC roles", () => {
    expect(Object.keys(ROLES)).toHaveLength(6);
    expect(ROLE_LABELS[ROLES.SUPER_ADMIN]).toBe("Super Admin");
    expect(ROLE_LABELS[ROLES.GRIEVANCE_REVIEWER]).toBe("Grievance Reviewer");
    expect(ADMIN_ROLES).toContain(ROLES.DEPARTMENT_ADMIN);
  });
});
