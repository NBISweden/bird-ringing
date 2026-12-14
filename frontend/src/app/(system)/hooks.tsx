import {
  useState,
  useCallback,
  ChangeEventHandler,
  useRef,
  useEffect,
  useTransition,
} from "react";
import useSWRMutation from "swr/mutation";
import { useClient, useModalsContext, AlertModal } from "./contexts";
import { useTranslation } from "./internationalization";
import {
  FormErrors,
  Options,
  ValueList,
  LicenseDefaults,
  RingColor,
  RingSeries,
  RingSpecification,
} from "./common";
import { Client, FieldValidationError } from "./client";
import useSWRImmutable from "swr/immutable";

export function useItemSelections(
  currentSubSet: Set<string>,
  attributeId: string,
) {
  const [selectedItems, setSelectedItems] = useState(new Set<string>());
  const handleItemSelection = useCallback<ChangeEventHandler<HTMLInputElement>>(
    (event) => {
      const id = event.target.getAttribute(attributeId);
      const checked = event.target.checked;
      if (id) {
        if (checked) {
          setSelectedItems((prev) => {
            const next = new Set(prev);
            next.add(id);
            return next;
          });
        } else {
          setSelectedItems((prev) => {
            const next = new Set(prev);
            next.delete(id);
            return next;
          });
        }
      }
    },
    [setSelectedItems, attributeId],
  );
  const allSelected = selectedItems.isSupersetOf(currentSubSet);
  const toggleItems = useCallback<() => void>(() => {
    const nextItems = allSelected
      ? selectedItems.difference(currentSubSet)
      : selectedItems.union(currentSubSet);
    setSelectedItems(nextItems);
  }, [selectedItems, setSelectedItems, allSelected, currentSubSet]);

  return {
    selectedItems,
    setSelectedItems,
    toggleItems,
    handleItemSelection,
    allSelected,
  };
}

export function useDebouncedValue<T>(value: T, timeout: number = 5000) {
  const [activeValue, setActiveValue] = useState<T>(value);
  const timerRef = useRef<number | null>(null);

  useEffect(() => {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    timerRef.current = window.setTimeout(() => {
      setActiveValue(value);
    }, timeout);
  }, [value, setActiveValue, timeout, timerRef]);
  return activeValue;
}

export function useActionWithoutCache<T>(
  SWRKey: string,
  action: () => Promise<T>,
) {
  const hasSent = useRef(false);
  const { data, isMutating, trigger, error } = useSWRMutation(SWRKey, action, {
    populateCache: false,
    revalidate: false,
  });
  useEffect(() => {
    if (hasSent.current) return;
    hasSent.current = true;
    trigger();
  });

  return { data, isLoading: isMutating, error };
}

export function useObjectState<T extends object>(
  initialValue: T,
): [T, (delta: Partial<T>) => void] {
  const [value, setValue] = useState<T>(initialValue);
  const updateValue = useCallback(
    (delta: Partial<T>) => {
      setValue((prev) => {
        return {
          ...prev,
          ...delta,
        };
      });
    },
    [setValue],
  );

  return [value, updateValue];
}

export function useNotImplementedModal() {
  const modalStack = useModalsContext();
  const { t } = useTranslation();

  const action = useCallback(
    (title?: string) => {
      modalStack.add({
        title: title || t("featureNotImplemented"),
        content: t("featureNotImplemented"),
        actions: [
          {
            label: t("closeModal"),
            action: () => {},
            type: "primary",
          },
        ],
      });
    },
    [modalStack, t],
  );
  return action;
}

export function useFilter<T>(items: (T & { term: string })[]) {
  const [filter, setFilter] = useState<string>("");
  const filterItems = filter.split(/\s+/).map((i) => i.toLowerCase());
  const filteredItems = items.filter((r) =>
    filterItems.some((fi) => r.term.toLowerCase().includes(fi)),
  );
  return {
    filteredItems,
    setFilter,
    filter,
  };
}

export async function fetchOptions<T extends keyof Options>([client, option]: [
  Client,
  T,
]): Promise<Options[T][]> {
  return client.fetchOptions<T>(option);
}

export function useOptions<T extends keyof Options>(
  option: T,
): { data: Options[T][]; isLoading: boolean; error: unknown } {
  const client = useClient();
  const { data, isLoading, error } = useSWRImmutable(
    [client, option],
    fetchOptions<T>,
    { fallback: [] },
  );
  return {
    data: data || [],
    isLoading,
    error,
  };
}

export async function fetchLicenseValue<T>([client, valueId, ids]: [
  Client,
  string,
  string[],
]): Promise<ValueList<T>> {
  return client.fetchLicenseValue<T>(valueId, undefined, ids);
}

export function useLicenseValue<T>(
  valueId: string,
  ids: string[],
): { data: ValueList<T> | undefined; isLoading: boolean; error: unknown } {
  const client = useClient();
  const { data, isLoading, error } = useSWRImmutable(
    [client, valueId, ids],
    fetchLicenseValue<T>,
    { fallback: [], revalidateOnMount: true },
  );
  return {
    data: data,
    isLoading,
    error,
  };
}

async function fetchLicenseDefaults([client]: [Client, "license_defaults"]) {
  return client.fetchLicenseDefaults();
}

export function useLicenseDefaults(): {
  data: LicenseDefaults | undefined;
  isLoading: boolean;
  error: unknown;
} {
  const client = useClient();
  const { data, isLoading, error } = useSWRImmutable(
    [client, "license_defaults"],
    fetchLicenseDefaults,
  );
  return { data, isLoading, error };
}

async function fetchRingSeries([client]: [Client, "ring_series"]) {
  return client.fetchRingSeries();
}

export function useRingSeries(): {
  data: RingSeries[];
  isLoading: boolean;
  error: unknown;
  mutate: () => Promise<unknown>;
} {
  const client = useClient();
  const { data, isLoading, error, mutate } = useSWRImmutable(
    [client, "ring_series"],
    fetchRingSeries,
  );
  return { data: data || [], isLoading, error, mutate };
}

async function fetchRingSpecifications([client]: [
  Client,
  "ring_specification",
]) {
  return client.fetchRingSpecifications();
}

export function useRingSpecifications(): {
  data: RingSpecification[];
  isLoading: boolean;
  error: unknown;
} {
  const client = useClient();
  const { data, isLoading, error } = useSWRImmutable(
    [client, "ring_specification"],
    fetchRingSpecifications,
  );
  return { data: data || [], isLoading, error };
}

async function fetchRingColors([client]: [Client, "ring_color"]) {
  return client.fetchRingColors();
}

export function useRingColors(): {
  data: RingColor[];
  isLoading: boolean;
  error: unknown;
} {
  const client = useClient();
  const { data, isLoading, error } = useSWRImmutable(
    [client, "ring_color"],
    fetchRingColors,
  );
  return { data: data || [], isLoading, error };
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type AnyFunc = (...args: any[]) => any | Promise<any>;

export function useFormSubmission<T extends AnyFunc>(
  submitAction: T,
  onSuccess: (r: ReturnType<T>) => void | Promise<unknown>,
  onFail: (e: FormErrors) => void,
) {
  const [isSubmitting, startSubmitting] = useTransition();
  const [errors, setErrors] = useState<FormErrors | undefined>(undefined);

  const submit = (...args: Parameters<T>): Promise<void> => {
    setErrors(undefined);
    return new Promise<void>((resolve) => {
      startSubmitting(async () => {
        try {
          const result = await submitAction(...args);
          await onSuccess(result);
        } catch (error) {
          let fieldErrors: FormErrors["fields"] = {};
          let nonFieldErrors: FormErrors["nonField"] = [];
          if (error instanceof FieldValidationError) {
            fieldErrors = error.fieldErrors;
            nonFieldErrors = error.nonFieldErrors;
          } else {
            const message =
              error instanceof Error ? error.message : String(error);
            nonFieldErrors = message.split("\n").filter(Boolean);
          }
          const nextErrors = {
            fields: fieldErrors,
            nonField: nonFieldErrors,
          };
          setErrors(nextErrors);
          onFail(nextErrors);
        } finally {
          resolve();
        }
      });
    });
  };
  const reset = useCallback(() => setErrors(undefined), [setErrors]);
  return {
    submit,
    errors,
    isSubmitting,
    reset,
  };
}

export function useDownloadRingOrderPdf() {
  const { t } = useTranslation();
  const client = useClient();
  const modals = useModalsContext();
  const [busy, setBusy] = useState(false);

  const download = useCallback(
    async (orderId: number) => {
      setBusy(true);
      try {
        // Loaded on demand, so react-pdf isn't part of the normal page bundle
        const [order, { pdf }, { RingOrderPdfDocument }] = await Promise.all([
          client.fetchRingOrder(orderId),
          import("@react-pdf/renderer"),
          import("@/components/RingOrderPfdDocument"),
        ]);
        const generatedAt = new Date();
        const blob = await pdf(
          <RingOrderPdfDocument
            order={order}
            generatedAt={generatedAt}
            t={t}
          />,
        ).toBlob();

        const url = URL.createObjectURL(blob);
        const date = generatedAt.toLocaleDateString("sv-SE"); // YYYY-MM-DD, local time
        Object.assign(document.createElement("a"), {
          href: url,
          download: `ring-pre-order-${order.id}-${date}.pdf`,
        }).click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch {
        modals.add(
          AlertModal(
            t("ringOrderPdfErrorTitle"),
            <p className="mb-0">{t("ringOrderPdfErrorMessage")}</p>,
            t("closeModal"),
          ),
        );
      } finally {
        setBusy(false);
      }
    },
    [client, modals, t],
  );

  return { download, busy };
}
