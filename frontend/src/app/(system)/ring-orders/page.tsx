"use client";
import { useState, Suspense, useEffect } from "react";
import Link from "next/link";
import useSWR from "swr";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { Client } from "../client";
import {
  PagedResponse,
  getPages,
  hrefWithParams,
  Page,
  RingOrder,
  RingSequence,
} from "../common";
import { useClient } from "../contexts";
import { useDebouncedValue } from "../hooks";
import { Translation, useTranslation } from "../internationalization";
import { Pagination } from "@/components/Pagination";
import { Alert } from "@/components/Alert";
import Icon from "@/components/Icon";
import { RingNumber } from "@/components/RingNumber";
import { formatRingSequence } from "@/components/RingSequenceEntryForm";
import Spinner from "@/components/Spinner";

type RingOrderColumnId =
  | "order"
  | "sequence"
  | "specification"
  | "quantity"
  | "status";

type ColumnProperties = {
  ordering?: {
    forward: string;
    reverse: string;
  };
  label: string;
};

async function fetchRingOrderPage([client, _ctx, page, search, ordering]: [
  Client,
  "ring_orders",
  number,
  string,
  string,
]): Promise<PagedResponse<RingOrder>> {
  return client.fetchRingOrderPage(page, search, ordering);
}

const emptyRingOrderPage: PagedResponse<RingOrder> = {
  results: [],
  next: null,
  previous: null,
  num_pages: 0,
  count: 0,
};

function renderCell(
  key: RingOrderColumnId,
  order: RingOrder,
  sequence: RingSequence,
  formatOption: Translation["formatOption"],
) {
  switch (key) {
    case "order":
      return order.id;
    case "sequence":
      return (
        <RingNumber
          value={formatRingSequence(
            sequence.series,
            sequence.start_number,
            sequence.end_number,
          )}
        />
      );
    case "specification":
      return sequence.specification.name;
    case "quantity":
      return sequence.quantity;
    case "status":
      return formatOption(sequence.status, {
        pre_order: "ringSequenceStatusPreOrder",
        ordered: "ringSequenceStatusOrdered",
        in_stock: "ringSequenceStatusInStock",
      });
  }
}

function ConnectedListView() {
  const params = useSearchParams();
  const page = params.get("page") || 1;
  const search = params.get("search") || "";
  const ordering = params.get("ordering") || "";
  const [query, setQuery] = useState<string>(search);
  const activeQuery = useDebouncedValue(query, 1000);
  const router = useRouter();
  const client = useClient();
  const pathname = usePathname();
  const { t } = useTranslation();

  useEffect(() => {
    if (search !== activeQuery) {
      router.push(
        hrefWithParams(pathname, undefined, undefined, activeQuery, ordering),
      );
    }
  }, [pathname, activeQuery, search, ordering, router]);

  const {
    data: ringOrderPage,
    error,
    isLoading,
  } = useSWR(
    [client, "ring_orders", page, search, ordering],
    fetchRingOrderPage,
    { fallbackData: emptyRingOrderPage, keepPreviousData: true },
  );
  const pages = getPages(pathname, params, ringOrderPage, t);
  const currentPage = hrefWithParams(pathname, params, page, search, ordering);

  return (
    <BaseListView
      isLoading={isLoading}
      error={error}
      orders={ringOrderPage.results}
      count={ringOrderPage.count}
      pages={pages}
      query={query}
      setQuery={setQuery}
      currentPage={currentPage}
      params={params}
    />
  );
}

function BaseListView({
  orders,
  count,
  pages,
  currentPage,
  query,
  setQuery,
  isLoading,
  error,
  params,
}: {
  orders: RingOrder[];
  count: number;
  pages: Page[];
  currentPage: string;
  query: string;
  setQuery: (q: string) => void;
  isLoading?: boolean;
  error?: unknown;
  params: URLSearchParams;
}) {
  const { t, formatOption } = useTranslation();
  const ordering = params.get("ordering") || "id";

  const columns: Record<RingOrderColumnId, ColumnProperties> = {
    order: {
      label: t("ringOrderListOrderId"),
      ordering: { forward: "id", reverse: "-id" },
    },
    sequence: { label: t("ringOrderCartSequence") },
    specification: { label: t("ringSequenceFormSpecification") },
    quantity: { label: t("ringSequenceFormQuantity") },
    status: { label: t("ringOrderListStatus") },
  };
  const columnKeys = Object.keys(columns) as RingOrderColumnId[];

  return (
    <div className="container">
      <h2>{t("ringOrderListHeading")}</h2>
      {error ? (
        <Alert type="danger">{t("ringOrderListLoadError")}</Alert>
      ) : null}
      <div className="input-group mb-3">
        <label
          className="input-group-text"
          id="table-filter-label"
          htmlFor="table-filter"
        >
          {t("ringOrderFilterLabel")}
        </label>
        <input
          id="table-filter"
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="form-control"
          placeholder={t("ringOrderFilterPlaceholder")}
          aria-label={t("ringOrderFilterDescription")}
          aria-describedby="table-filter-label"
        />
      </div>
      <div className="d-flex flex-row align-items-center gap-3">
        <Pagination pages={pages} currentPage={currentPage} />
        {isLoading ? <Spinner className="mb-3" /> : <></>}
      </div>
      <table className="table">
        <thead>
          <tr>
            {columnKeys.map((key) => {
              const c = columns[key];
              const direction =
                c.ordering?.forward === ordering
                  ? "+"
                  : c.ordering?.reverse === ordering
                    ? "-"
                    : null;

              const updatedParams = new URLSearchParams(params);
              if (c.ordering) {
                updatedParams.set(
                  "ordering",
                  direction === "+" ? c.ordering.reverse : c.ordering.forward,
                );
              }
              const href = "?" + updatedParams.toString();

              return (
                <th key={key} scope="col">
                  {c.ordering ? (
                    <Link className="text-nowrap" href={href}>
                      {c.label}{" "}
                      {direction ? (
                        direction === "+" ? (
                          <Icon icon="caret-down-fill" />
                        ) : (
                          <Icon icon="caret-up-fill" />
                        )
                      ) : null}
                    </Link>
                  ) : (
                    c.label
                  )}
                </th>
              );
            })}
          </tr>
        </thead>
        <tbody>
          {orders.flatMap((order) =>
            order.sequences.map((sequence) => (
              <tr key={sequence.id}>
                {columnKeys.map((key) => (
                  <td key={key}>
                    {renderCell(key, order, sequence, formatOption)}
                  </td>
                ))}
              </tr>
            )),
          )}
        </tbody>
      </table>
      {count === 0 && !query && !isLoading ? (
        <p>{t("ringOrderListEmpty")}</p>
      ) : null}
      <Pagination pages={pages} currentPage={currentPage} />
    </div>
  );
}

export default function RingOrdersListView() {
  return (
    <Suspense
      fallback={
        <BaseListView
          query=""
          setQuery={() => {}}
          orders={[]}
          count={0}
          params={new URLSearchParams()}
          pages={[]}
          currentPage=""
        />
      }
    >
      <ConnectedListView />
    </Suspense>
  );
}
