import { describe, it, expect } from "vitest";
import { cn, formatRelative } from "@/lib/utils";
import { countryLabel } from "@/lib/constants";

describe("utils", () => {
  it("merges class names", () => {
    expect(cn("a", "b", false && "c")).toBe("a b");
  });

  it("formats just now", () => {
    expect(formatRelative(new Date())).toBe("just now");
  });

  it("returns country label by code", () => {
    expect(countryLabel("kz")).toBe("Kazakhstan");
    expect(countryLabel("uz")).toBe("Uzbekistan");
    expect(countryLabel(null)).toBe("");
  });
});
