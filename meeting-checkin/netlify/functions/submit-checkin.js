const { getSupabaseAdmin, jsonResponse } = require("./_supabase");

exports.handler = async (event) => {
  if (event.httpMethod !== "POST") {
    return jsonResponse(405, { error: "Method not allowed" });
  }

  try {
    const body = JSON.parse(event.body || "{}");
    const token = String(body.token || "").trim();
    const attendeeName = String(body.attendee_name || "").trim();
    if (!token || !attendeeName) {
      return jsonResponse(400, { error: "token and attendee_name are required" });
    }

    const supabase = getSupabaseAdmin();
    const { data: meeting, error: meetingErr } = await supabase
      .from("meetings")
      .select("id")
      .eq("token", token)
      .single();

    if (meetingErr || !meeting) {
      return jsonResponse(404, { error: "Meeting not found" });
    }

    const payload = {
      meeting_id: meeting.id,
      attendee_name: attendeeName,
      checkin_time: new Date().toISOString(),
    };
    const { error: upsertErr } = await supabase
      .from("checkins")
      .upsert(payload, { onConflict: "meeting_id,attendee_name" });

    if (upsertErr) {
      return jsonResponse(500, { error: upsertErr.message });
    }

    return jsonResponse(200, { ok: true });
  } catch (err) {
    return jsonResponse(500, { error: String(err.message || err) });
  }
};
