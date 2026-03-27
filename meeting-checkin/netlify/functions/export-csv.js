const { getSupabaseAdmin } = require("./_supabase");

function csvEscape(value) {
  const str = String(value ?? "");
  if (str.includes(",") || str.includes('"') || str.includes("\n")) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

exports.handler = async (event) => {
  if (event.httpMethod !== "GET") {
    return {
      statusCode: 405,
      body: "Method not allowed",
    };
  }

  try {
    const token = String((event.queryStringParameters || {}).token || "").trim();
    if (!token) {
      return { statusCode: 400, body: "token is required" };
    }

    const supabase = getSupabaseAdmin();
    const { data: meeting, error: meetingErr } = await supabase
      .from("meetings")
      .select("id, meeting_name")
      .eq("token", token)
      .single();

    if (meetingErr || !meeting) {
      return { statusCode: 404, body: "Meeting not found" };
    }

    const { data: rows, error: listErr } = await supabase
      .from("checkins")
      .select("attendee_name, checkin_time")
      .eq("meeting_id", meeting.id)
      .order("checkin_time", { ascending: true })
      .order("attendee_name", { ascending: true });

    if (listErr) {
      return { statusCode: 500, body: listErr.message };
    }

    const csvLines = ["attendee_name,checkin_time"];
    for (const row of rows || []) {
      csvLines.push(
        `${csvEscape(row.attendee_name)},${csvEscape(row.checkin_time)}`
      );
    }

    const filename = `checkins_${token}.csv`;
    return {
      statusCode: 200,
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": `attachment; filename="${filename}"`,
      },
      body: "\uFEFF" + csvLines.join("\n"),
    };
  } catch (err) {
    return { statusCode: 500, body: String(err.message || err) };
  }
};
