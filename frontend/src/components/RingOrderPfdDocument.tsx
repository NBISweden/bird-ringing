import { Document, Page, StyleSheet, Text, View } from "@react-pdf/renderer";
import type { useTranslation } from "../app/(system)/internationalization";
// import { buildRingOrderPdfData } from "./RingOrderPdfButton";
import type { RingOrder } from "@/app/(system)/common";
import { formatRingSequence } from "@/components/RingSequenceEntryForm";

export function buildRingOrderPdfData(order: RingOrder) {
  const rows = order.sequences.map((s) => ({
    sequence: formatRingSequence(s.series, s.start_number, s.end_number),
    series: s.series,
    specification: s.specification,
    quantity: s.quantity,
  }));

  const specifications = [
    ...new Map(
      order.sequences.map((s) => [s.specification.id, s.specification]),
    ).values(),
  ].sort((a, b) => a.name.localeCompare(b.name));

  return {
    rows,
    specifications,
    total: rows.reduce((n, r) => n + r.quantity, 0),
  };
}

type Translate = ReturnType<typeof useTranslation>["t"];
type PdfData = ReturnType<typeof buildRingOrderPdfData>;

interface Column<T> {
  header: string;
  width: string;
  value: (item: T) => string;
  mono?: boolean;
  right?: boolean;
}

interface Props {
  order: RingOrder;
  generatedAt: Date;
  t: Translate;
}

const styles = StyleSheet.create({
  page: { padding: 36, fontSize: 9 },
  title: { fontSize: 14, fontFamily: "Helvetica-Bold", marginBottom: 4 },
  sectionTitle: {
    fontSize: 11,
    fontFamily: "Helvetica-Bold",
    marginTop: 20,
    marginBottom: 4,
  },
  row: {
    flexDirection: "row",
    borderBottomWidth: 0.5,
    borderBottomColor: "#ccc",
  },
  headerRow: {
    flexDirection: "row",
    borderBottomWidth: 1,
    fontFamily: "Helvetica-Bold",
  },
  specifications: {
    marginTop: "auto",
    marginBottom: 20,
    borderTopWidth: 1,
  },
  cell: { padding: 3 },
  bold: { fontFamily: "Helvetica-Bold" },
  mono: { fontFamily: "Courier" },
  right: { textAlign: "right" },
  footer: {
    position: "absolute",
    bottom: 20,
    right: 36,
    fontSize: 8,
  },
});

function Table<T>({ columns, items }: { columns: Column<T>[]; items: T[] }) {
  const cellStyle = (column: Column<T>) => [
    styles.cell,
    { width: column.width },
    ...(column.right ? [styles.right] : []),
  ];

  return (
    <View>
      <View style={styles.headerRow}>
        {columns.map((column, i) => (
          <Text key={i} style={cellStyle(column)}>
            {column.header}
          </Text>
        ))}
      </View>
      {items.map((item, rowIndex) => (
        <View key={rowIndex} style={styles.row} wrap={false}>
          {columns.map((column, i) => (
            <Text
              key={i}
              style={[
                ...cellStyle(column),
                ...(column.mono ? [styles.mono] : []),
              ]}
            >
              {column.value(item)}
            </Text>
          ))}
        </View>
      ))}
    </View>
  );
}

export function RingOrderPdfDocument({ order, generatedAt, t }: Props) {
  const data = buildRingOrderPdfData(order);
  const title = t("ringOrderPdfTitle", { id: order.id });
  const generated = generatedAt.toLocaleString("sv-SE", {
    dateStyle: "short",
    timeStyle: "short",
  });
  const yesNo = (value: boolean) => (value ? t("yes") : t("no"));

  const sequenceColumns: Column<PdfData["rows"][number]>[] = [
    {
      header: t("ringOrderCartSequence"),
      width: "21%",
      value: (r) => r.sequence,
      mono: true,
    },
    {
      header: t("ringSequenceFormSpecification"),
      width: "17%",
      value: (r) => r.specification.name,
    },
    {
      header: t("ringSpecificationTypeCode"),
      width: "8%",
      value: (r) => r.specification.type_code.name,
    },
    {
      header: t("ringSpecificationMaterial"),
      width: "12%",
      value: (r) => r.specification.material.name,
    },
    {
      header: t("ringSpecificationVariant"),
      width: "12%",
      value: (r) => r.specification.variant.name,
    },
    {
      header: t("ringSeriesFormColor"),
      width: "9%",
      value: (r) => r.series.color?.name ?? "–",
    },
    {
      header: t("ringSeriesFormIsEuring"),
      width: "7%",
      value: (r) => yesNo(r.series.is_euring),
    },
    {
      header: t("ringSeriesFormHasWebAddress"),
      width: "6%",
      value: (r) => yesNo(r.series.has_web_address),
    },
    {
      header: t("ringSequenceFormQuantity"),
      width: "8%",
      value: (r) => r.quantity.toString(),
      right: true,
    },
  ];

  const specificationColumns: Column<PdfData["specifications"][number]>[] = [
    {
      header: t("ringSequenceFormSpecification"),
      width: "30%",
      value: (s) => s.name,
    },
    {
      header: t("ringSpecificationTypeCode"),
      width: "10%",
      value: (s) => s.type_code.name,
    },
    {
      header: t("ringSpecificationDiameter"),
      width: "15%",
      value: (s) => s.diameter.toString() + " mm",
      right: true,
    },
    {
      header: t("ringSpecificationThickness"),
      width: "15%",
      value: (s) => s.thickness.toString() + " mm",
      right: true,
    },
    {
      header: t("ringSpecificationHeight"),
      width: "15%",
      value: (s) => s.height.toString() + " mm",
      right: true,
    },
    {
      header: t("ringSpecificationWeight"),
      width: "15%",
      value: (s) => s.weight.toString() + " g",
      right: true,
    },
  ];

  return (
    <Document title={title}>
      <Page size="A4" style={styles.page}>
        <Text style={styles.title}>{title}</Text>
        <Text>{t("createdAt", { date: generated })}</Text>

        <Text style={styles.sectionTitle}>
          {t("ringOrderPdfSequencesTitle")}
        </Text>
        <Table columns={sequenceColumns} items={data.rows} />
        <Text style={[styles.cell, styles.bold, styles.right]}>
          {t("total")}: {data.total.toString()}
        </Text>

        <View style={styles.specifications} wrap={false}>
          <Text style={styles.sectionTitle}>
            {t("ringOrderPdfSpecificationsTitle")}
          </Text>
          <Table columns={specificationColumns} items={data.specifications} />
        </View>

        <Text
          style={styles.footer}
          fixed
          render={({
            pageNumber,
            totalPages,
          }: {
            pageNumber: number;
            totalPages: number;
          }) => `${title} – ${pageNumber} / ${totalPages}`}
        />
      </Page>
    </Document>
  );
}
