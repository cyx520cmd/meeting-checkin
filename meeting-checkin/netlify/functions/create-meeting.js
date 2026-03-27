const crypto = require("crypto");
const { getSupabaseAdmin, jsonResponse } = require("./_supabase");

function createToken() {
  return crypto.randomBytes(16).toString("base64url");
}

exports.handler = async (event) => {
  if (event.httpMethod !== "POST") {
    return jsonResponse(405, { error: "Method not allowed" });
  }

  try {
    const body = JSON.parse(event.body || "{}");
    const meetingName = String(body.meeting_name || "").trim();
    if (!meetingName) {
      return jsonResponse(400, { error: "meeting_name is required" });
    }

    const token = createToken();
    const supabase = getSupabaseAdmin();
    const { data, error } = await supabase
      .from("meetings")
      .insert({ token, meeting_name: meetingName })
      .select("id, token, meeting_name, created_at")
      .single();

    if (error) {
      return jsonResponse(500, { error: error.message });
    }

    return jsonResponse(200, { meeting: data });
  } catch (err) {
    return jsonResponse(500, { error: String(err.message || err) });
  }
};
