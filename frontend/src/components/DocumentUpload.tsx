import { useClient } from "@/app/(system)/contexts";
import { useTranslation } from "@/app/(system)/internationalization";
import { useRef, useState } from "react";
import Icon from "@/components/Icon";

export function DocumentUpload({
  onUpload,
  onUpdated,
}: {
  onUpload: (any) => Promise<void>;
  onUpdated: () => unknown | Promise<unknown>;
}) {
  const { t } = useTranslation();

  const fileInput = useRef<HTMLInputElement>(null);
  const submitting = useRef(false);

  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function upload() {
    if (!selectedFile || submitting.current) return;

    submitting.current = true;
    setIsUploading(true);
    setError("");
    setMessage("");

    try {
      await onUpload(selectedFile);
    } catch (uploadError) {
      setError(
        uploadError instanceof Error
          ? uploadError.message
          : String(uploadError),
      );
      submitting.current = false;
      setIsUploading(false);
      return;
    }

    // The upload succeeded. Don't leave the file selected for re-upload.
    setSelectedFile(null);
    setMessage(t("licenseDocumentUploadSuccess"));

    try {
      await onUpdated();
    } catch {
      setError(t("licenseDocumentRefreshError"));
    } finally {
      submitting.current = false;
      setIsUploading(false);
    }
  }

  return (
    <>
      <input
        ref={fileInput}
        type="file"
        hidden
        onChange={(event) => {
          const file = event.currentTarget.files?.[0] ?? null;
          if (file) {
            setSelectedFile(file);
            setError("");
            setMessage("");
          }

          // Allows the same file to be selected again later.
          event.currentTarget.value = "";
        }}
      />

      <button
        type="button"
        className="btn btn-outline-secondary ms-2 col-auto"
        disabled={isUploading}
        onClick={() => fileInput.current?.click()}
      >
        <Icon icon="file-earmark-plus" />
        <span className="ms-2">{t("licenseDocumentAdd")}</span>
      </button>
      {selectedFile && (
        <div
          className="col-12 mt-3 p-3 border rounded"
          role="group"
          aria-label={t("licenseDocumentConfirm")}
        >
          <p>
            {t("licenseDocumentSelected")}: <strong>{selectedFile.name}</strong>
          </p>

          <button
            type="button"
            className="btn btn-primary me-2"
            disabled={isUploading}
            onClick={upload}
          >
            {isUploading
              ? t("licenseDocumentUploading")
              : t("licenseDocumentUpload")}
          </button>
          <button
            type="button"
            className="btn btn-outline-secondary"
            disabled={isUploading}
            onClick={() => {
              setSelectedFile(null);
              setError("");
              setMessage("");
            }}
          >
            {t("licenseDocumentCancel")}
          </button>
          {error && (
            <p role="alert" className="text-danger m-2">
              <Icon icon="exclamation-triangle-fill me-1" />
              {error}
            </p>
          )}
        </div>
      )}
      {message && (
        <p role="status" className="text-primary m-2">
          {message === t("licenseDocumentUploadSuccess") && (
            <Icon icon="check-circle-fill me-1" />
          )}
          {message}
        </p>
      )}
    </>
  );
}
