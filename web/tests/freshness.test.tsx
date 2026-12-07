import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { DataFreshnessIndicator } from "@/components/app/data-freshness-indicator";
import { StatusBadge } from "@/components/app/status-badge";

describe("freshness labels", () => {
  it("labels simulated data explicitly and shows the provider", () => {
    render(<DataFreshnessIndicator freshness="simulated" provider="Demo provider" />);
    expect(screen.getByText("Simulated demo")).toBeInTheDocument();
    expect(screen.getByText(/Demo provider/)).toBeInTheDocument();
  });

  it("labels unavailable data without pretending it is zero", () => {
    render(<DataFreshnessIndicator freshness="unavailable" />);
    expect(screen.getByText("Unavailable")).toBeInTheDocument();
  });
});

describe("status badge", () => {
  it("renders human-readable status", () => {
    render(<StatusBadge status="under_review" />);
    expect(screen.getByText("under review")).toBeInTheDocument();
  });
});
