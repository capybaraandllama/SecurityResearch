"use server";

// A deliberately ordinary server function: the point of the lab is that the
// vulnerability sits in the Flight decoder that runs *before* this is called,
// so any app with a Server Function endpoint (or RSC at all) is exposed.
export async function greet(formData) {
  const name = String(formData.get("name") || "student");
  return { greeting: `hello ${name}` };
}
