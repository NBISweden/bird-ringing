"use client";

import { useRef, useState } from "react";
import { useTranslation } from "../internationalization";

export default function RingOrdersListView() {
  const { t } = useTranslation();
  return (
    <div className="container">
      <h2>{t("ringOrderListHeading")}</h2>
      <p>Test to see that the navigation to /ring-orders works.</p>
    </div>
  );
}
