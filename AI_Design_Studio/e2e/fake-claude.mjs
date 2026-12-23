/** Stands in for the Claude API, so the whole product runs without a key, network or cost. */
import { createServer } from "node:http";

let calls = 0;

createServer(async (request, response) => {
  if (request.method !== "POST") return response.end("ok");
  let body = "";
  for await (const chunk of request) body += chunk;
  const { model, messages } = JSON.parse(body);
  const input = JSON.parse(messages[0].content);
  calls += 1;
  const brief = {
    summary: `Draft for ${input.submission.business_name}. Feedback: ${input.reviewer_feedback ?? "none"}`,
    audience: [{ name: "Neighbours", needs: ["Fresh bread before work"] }],
    goals: ["Online orders"],
    primary_call_to_action: "Order your loaf",
    tone: ["Warm"],
    sections: ["Hero", "Breads", "Order"].map((name) => ({ name, purpose: "Sell" })),
    assumptions: [],
    open_questions: [],
  };
  response.setHeader("content-type", "application/json");
  response.end(
    JSON.stringify({
      id: `msg_${calls}`,
      type: "message",
      role: "assistant",
      model,
      content: [{ type: "text", text: JSON.stringify(brief) }],
      stop_reason: "end_turn",
      stop_sequence: null,
      usage: { input_tokens: 100, output_tokens: 50 },
    }),
  );
}).listen(Number(process.env.PORT), "127.0.0.1");
