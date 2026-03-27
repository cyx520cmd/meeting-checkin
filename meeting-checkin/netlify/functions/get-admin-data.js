const { getSupabaseAdmin, jsonResponse } = require("./_supabase");

exports.handler = async (event) => {
  if (event.httpMethod !== "GET") {
    return jsonResponse(405, { error: "Method not allowed" });
  }

  try {
    const token = String((event.queryStringParameters || {}).token || "").trim();
    if (!token) {
      return jsonResponse(400, { error: "token is required" });
    }

    const supabase = getSupabaseAdmin();
    const { data: meeting, error: meetingErr } = await supabase
      .from("meetings")
      .select("id, token, meeting_name, created_at")
      .eq("token", token)
      .single();

    if (meetingErr || !meeting) {
      return jsonResponse(404, { error: "Meeting not found" });
    }

    const { data: checkins, error: checkinErr } = await supabase
      .from("checkins")
      .select("attendee_name, checkin_time")
      .eq("meeting_id", meeting.id)
      .order("checkin_time", { ascending: true })
      .order("attendee_name", { ascending: true });

    if (checkinErr) {
      return jsonResponse(500, { error: checkinErr.message });
    }

    return jsonResponse(200, { meeting, checkins: checkins || [] });
  } catch (err) {
    return jsonResponse(500, { error: String(err.message || err) });
  }
};
