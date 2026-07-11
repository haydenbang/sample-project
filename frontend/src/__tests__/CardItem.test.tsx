import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CardItem } from "../components/common/CardItem";

describe("CardItem", () => {
  it("제목을 표시한다", () => {
    render(<CardItem title="무선 키보드" />);
    expect(screen.getByTestId("card-item")).toHaveTextContent("무선 키보드");
  });

  it("badge 와 footer 영역을 렌더한다", () => {
    render(
      <CardItem title="t" badge={<span>배지</span>} footer={<span>푸터</span>} />,
    );
    expect(screen.getByText("배지")).toBeInTheDocument();
    expect(screen.getByText("푸터")).toBeInTheDocument();
  });
});
