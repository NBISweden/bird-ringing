export const dynamic = "force-static";

export async function GET() {
  return Response.json({
    commit: process.env.NEXT_PUBLIC_BUILD_GIT_COMMIT || null,
    branch: process.env.NEXT_PUBLIC_BUILD_GIT_BRANCH || null,
  });
}
