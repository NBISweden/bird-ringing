import { FieldValidationError } from "@/app/(system)/client";
import {
  formatLegacyRingNumber,
  formatRingNumber,
  FormErrors,
  parsePositiveInteger,
  RingColor,
  RingSeriesInput,
} from "@/app/(system)/common";
import { useTranslation } from "@/app/(system)/internationalization";
import { Alert } from "./Alert";
import { RingNumber } from "./RingNumber";
import {
  FieldErrors,
  SelectInput,
  TextInput,
  VerticalField,
} from "./InputFields";
import { useState } from "react";

const fieldIdPrefix = "ring-series-";

// The match pattern follows a guide from International Ornithologists’ Union,
// provided by the Bird Ringing Center Sweden
const DISCOURAGED_CHARACTER = /[^ACEHJKLMNPTUVXY0-9]/g;

// The EURING Exchange Code only allows the letters A-Z in ring numbers
const NON_EURING_LETTER = /[^\P{L}A-Z]/gu;

// The Set will remove duplicates. The sorting ensures that the warning text
// doesn't change when entering different letters but stays stable while typing.
function findCharacters(value: string, pattern: RegExp): string[] {
  const matches = value.toUpperCase().match(pattern) ?? [];
  return [...new Set(matches)].sort();
}

const MAX_PREFIX_LENGTH = 9;
const MAX_RING_NUMBER_LENGTH = 10;

type SeriesErrors = {
  prefix?: "characters" | "endsWithDigit";
  number_of_digits?: "invalid" | "tooLong";
};

type ParsedSeries =
  | { prefix: string; numberOfDigits: number }
  | { errors: SeriesErrors };

// The prefix is entered without padding and may be empty, but it can't end
// with a digit: digits at the end belong to the rightmost row of numbers, so
// AB1 with 4 digits would print the same ring numbers as AB with 5 digits.
// Ring numbers with digits only have an empty prefix.
function parseSeries(prefix: string, digits: string): ParsedSeries {
  const errors: SeriesErrors = {};
  if (!/^[\p{L}0-9]*$/u.test(prefix)) {
    errors.prefix = "characters";
  } else if (/[0-9]$/.test(prefix)) {
    errors.prefix = "endsWithDigit";
  }
  const numberOfDigits = parsePositiveInteger(digits);
  if (numberOfDigits === null) {
    errors.number_of_digits = "invalid";
  } else if (prefix.length + numberOfDigits > MAX_RING_NUMBER_LENGTH) {
    errors.number_of_digits = "tooLong";
  }
  if (numberOfDigits === null || errors.prefix || errors.number_of_digits) {
    return { errors };
  }
  return { prefix, numberOfDigits };
}

export function RingSeriesEntryForm({
  colors,
  onSubmit,
  onClose,
}: {
  colors: RingColor[];
  onSubmit: (values: RingSeriesInput) => Promise<void>;
  onClose: () => void;
}) {
  const { t, format } = useTranslation();
  const [prefix, setPrefix] = useState("");
  // Until the user enters a number of digits, it fills the ring number up to
  // the maximum length, to encourage 10 character ring numbers.
  const [enteredNumberOfDigits, setNumberOfDigits] = useState<string | null>(
    null,
  );
  const numberOfDigits =
    enteredNumberOfDigits ?? String(MAX_RING_NUMBER_LENGTH - prefix.length);
  const [hasWebAddress, setHasWebAddress] = useState(false);
  // Only changes the preview, it is not saved
  const [showLegacyFormat, setShowLegacyFormat] = useState(false);
  const [colorId, setColorId] = useState<number | "">("");
  const [errors, setErrors] = useState<FormErrors | undefined>(undefined);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const parsed = parseSeries(prefix, numberOfDigits);
  const discouragedCharacters = findCharacters(prefix, DISCOURAGED_CHARACTER);
  const nonEuringLetters = findCharacters(prefix, NON_EURING_LETTER);

  const fieldErrors = Object.fromEntries(
    Object.entries(errors?.fields || {}).map(([field, messages]) => [
      `${fieldIdPrefix}${field}`,
      messages,
    ]),
  );

  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        if ("errors" in parsed) {
          const { prefix: prefixError, number_of_digits: digitsError } =
            parsed.errors;
          setErrors({
            fields: {
              ...(prefixError
                ? {
                    prefix: [
                      prefixError === "characters"
                        ? t("ringSeriesFormPrefixCharacters")
                        : t("ringSeriesFormPrefixEndsWithDigit"),
                    ],
                  }
                : {}),
              ...(digitsError
                ? {
                    number_of_digits: [
                      digitsError === "invalid"
                        ? t("ringSeriesFormNumberOfDigitsInvalid")
                        : t("ringSeriesFormRingNumberTooLong", {
                            length: MAX_RING_NUMBER_LENGTH,
                          }),
                    ],
                  }
                : {}),
            },
            nonField: [],
          });
          return;
        }
        setErrors(undefined);
        setIsSubmitting(true);
        try {
          await onSubmit({
            prefix: parsed.prefix,
            number_of_digits: parsed.numberOfDigits,
            // All ring numbers are shown in the EURING format, which is only
            // valid when the prefix has no letters outside A-Z
            is_euring: nonEuringLetters.length === 0,
            has_web_address: hasWebAddress,
            color_id: colorId === "" ? null : colorId,
          });
          onClose();
        } catch (error) {
          if (error instanceof FieldValidationError) {
            setErrors({
              fields: error.fieldErrors,
              nonField: error.nonFieldErrors,
            });
          } else {
            const message =
              error instanceof Error ? error.message : String(error);
            setErrors({ fields: {}, nonField: [message] });
          }
        } finally {
          setIsSubmitting(false);
        }
      }}
    >
      <FieldErrors errors={fieldErrors}>
        {errors && errors.nonField.length > 0 ? (
          <Alert type="danger">
            {errors.nonField.length === 1 ? (
              <p className="mb-0">{errors.nonField[0]}</p>
            ) : (
              <ul className="mb-0">
                {errors.nonField.map((message, i) => (
                  <li key={i}>{message}</li>
                ))}
              </ul>
            )}
          </Alert>
        ) : null}
        <VerticalField
          label={t("ringSeriesFormPrefix")}
          id={`${fieldIdPrefix}prefix`}
          helpText={
            <>
              {t("ringSeriesFormPrefixHelp")}
              <span role="status" className="d-block">
                {discouragedCharacters.length > 0 ? (
                  <span className="text-warning-emphasis">
                    <i
                      className="bi bi-exclamation-triangle-fill me-1"
                      aria-hidden="true"
                    />
                    {t("ringSeriesFormPrefixDiscouraged", {
                      characters: discouragedCharacters.join(", "),
                    })}
                  </span>
                ) : null}
                {nonEuringLetters.length > 0 ? (
                  <span className="d-block text-warning-emphasis">
                    <i
                      className="bi bi-exclamation-triangle-fill me-1"
                      aria-hidden="true"
                    />
                    {t("ringSeriesFormPrefixNotEuring", {
                      characters: nonEuringLetters.join(", "),
                    })}
                  </span>
                ) : null}
              </span>
            </>
          }
        >
          <TextInput
            type="text"
            className="font-monospace"
            maxLength={MAX_PREFIX_LENGTH}
            value={prefix}
            onChange={(e) =>
              // Blanks and periods are padding, which the formatting adds, and
              // ring numbers are written in upper case
              setPrefix(e.target.value.replace(/[\s.]/g, "").toUpperCase())
            }
          />
        </VerticalField>
        <VerticalField
          label={t("ringSeriesFormNumberOfDigits")}
          id={`${fieldIdPrefix}number_of_digits`}
          required
        >
          <TextInput
            type="number"
            min={1}
            step={1}
            value={numberOfDigits}
            onChange={(e) => setNumberOfDigits(e.target.value)}
          />
        </VerticalField>
        <div className="form-check mb-3">
          <input
            className="form-check-input border border-dark"
            type="checkbox"
            checked={hasWebAddress}
            onChange={(e) => setHasWebAddress(e.target.checked)}
            id={`${fieldIdPrefix}has_web_address`}
          />
          <label
            className="form-check-label"
            htmlFor={`${fieldIdPrefix}has_web_address`}
          >
            {t("ringSeriesFormHasWebAddress")}
          </label>
        </div>
        {"errors" in parsed ? null : (
          <div className="d-flex justify-content-between align-items-center gap-3 mb-3">
            <p className="mb-0">
              {format("ringSeriesFormPreview", {
                ringNumber: (
                  <RingNumber
                    value={(showLegacyFormat
                      ? formatLegacyRingNumber
                      : formatRingNumber)(
                      {
                        prefix: parsed.prefix,
                        number_of_digits: parsed.numberOfDigits,
                      },
                      0,
                    )}
                  />
                ),
                digits: parsed.numberOfDigits,
              })}
            </p>
            <div className="form-check mb-0">
              <input
                className="form-check-input border border-dark"
                type="checkbox"
                checked={showLegacyFormat}
                onChange={(e) => setShowLegacyFormat(e.target.checked)}
                id={`${fieldIdPrefix}show_legacy_format`}
              />
              <label
                className="form-check-label"
                htmlFor={`${fieldIdPrefix}show_legacy_format`}
              >
                {t("ringSeriesFormShowLegacyFormat")}
              </label>
            </div>
          </div>
        )}
        <VerticalField
          label={t("ringSeriesFormColor")}
          id={`${fieldIdPrefix}color_id`}
        >
          <SelectInput<number | "">
            options={[
              { value: "", label: t("ringSeriesFormNoColor") },
              ...colors.map((c) => ({ value: c.id, label: c.name })),
            ]}
            value={colorId}
            onChange={(value) => setColorId(value)}
          />
        </VerticalField>
        <div className="d-flex justify-content-end gap-2 mt-4">
          <button
            type="button"
            className="btn btn-outline-secondary"
            onClick={onClose}
            disabled={isSubmitting}
          >
            {t("ringSeriesFormCancel")}
          </button>
          <button
            type="submit"
            className="btn btn-secondary"
            disabled={isSubmitting}
          >
            {t("ringSeriesFormAdd")}
          </button>
        </div>
      </FieldErrors>
    </form>
  );
}
