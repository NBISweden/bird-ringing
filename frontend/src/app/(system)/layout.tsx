"use client";
import Sidebar, { NavItem } from "@/components/Sidebar";
import { RequireAuth } from "../../components/AuthProvider";
import { ClientProvider } from "@/components/ClientProvider";
import { useTranslation } from "./internationalization";

export default function SystemLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const { t } = useTranslation();
  const navItems: NavItem[] = [
    {
      type: "item",
      label: t("dashboard"),
      href: "/welcome",
      id: "dashboard",
      icon: "bi-speedometer",
    },
    {
      type: "item",
      label: t("licenseListView"),
      href: "/licenses",
      id: "licenses",
      icon: "bi-journal-check",
      permissions: ["view_licensesequence"],
    },
    {
      type: "item",
      label: t("actorListView"),
      href: "/actors",
      id: "ringare",
      icon: "bi-person-lines-fill",
      permissions: ["view_actor"],
    },
    {
      type: "item",
      label: "Permissions",
      href: "/permissions",
      id: "permissions",
      icon: "bi-award",
      permissions: ["view_licensepermissiontype"],
    },
    {
      type: "item",
      label: t("ringOrdersListPageTitle"),
      href: "/ring-orders",
      id: "ring-orders",
      icon: "bi-circle",
      permissions: ["view_ringorder"],
    },
    {
      type: "subitem",
      parentHref: "/ring-orders",
      label: t("ringOrderCreateView"),
      href: "/ring-orders/create",
      id: "ring-order-create",
      permissions: ["add_ringorder"],
    },
  ];

  return (
    <RequireAuth>
      <Sidebar items={navItems} />
      <ClientProvider>
        <main className="flex-grow-1 p-3 h-100 overflow-auto">{children}</main>
      </ClientProvider>
    </RequireAuth>
  );
}
