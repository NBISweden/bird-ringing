import useSWRImmutable from "swr/immutable";

type BuildInfoData = {
  commit: string | null;
  branch: string | null;
};

function isBuildInfo(value: unknown): value is BuildInfoData {
  if (!value || typeof value !== "object") return false;
  if (!("commit" in value) || !("branch" in value)) return false;

  return (
    (typeof value.commit === "string" || value.commit === null) &&
    (typeof value.branch === "string" || value.branch === null)
  );
}

async function fetchBuildInfo(url: string): Promise<BuildInfoData> {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);

  const data: unknown = await response.json();
  if (!isBuildInfo(data)) throw new Error("Invalid build info");
  return data;
}

export default function BuildInfo() {
  const { data: info, error } = useSWRImmutable<BuildInfoData, Error>(
    "/build-info.json",
    fetchBuildInfo,
  );

  if (error) return <div>Could not load build info: {error.message}</div>;
  if (!info) return <div>Loading build info...</div>;

  return (
    <div className="build-info mt-4">
      <h2>Build info</h2>
      <div>
        Commit: <code>{info.commit ?? " "}</code>
      </div>
      <div>
        Branch: <code>{info.branch ?? " "}</code>
      </div>
    </div>
  );
}
