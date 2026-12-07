import { render, screen } from "@testing-library/react";
import { domAnimation, LazyMotion } from "motion/react";
import { describe, expect, it } from "vitest";

import { RollingNumber } from "@/components/app/rolling-number";

function renderWithMotion(ui: React.ReactElement) {
  return render(
    <LazyMotion features={domAnimation} strict>
      {ui}
    </LazyMotion>
  );
}

describe("RollingNumber", () => {
  it("shows an em dash for missing values, never zero", () => {
    renderWithMotion(<RollingNumber value={null} />);
    expect(screen.getByText("—")).toBeInTheDocument();
    expect(screen.queryByText("0")).not.toBeInTheDocument();
  });

  it("renders a real reading as text", () => {
    renderWithMotion(<RollingNumber value={42} />);
    expect(screen.getByText("42")).toBeInTheDocument();
  });
});
