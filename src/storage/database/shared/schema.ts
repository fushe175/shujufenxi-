import { pgTable, serial, timestamp, index, pgPolicy, varchar, text, jsonb, boolean, integer } from "drizzle-orm/pg-core"
import { sql } from "drizzle-orm"



export const healthCheck = pgTable("health_check", {
	id: serial().notNull(),
	updatedAt: timestamp("updated_at", { withTimezone: true, mode: 'string' }).defaultNow(),
});

export const ticketProcessingLogs = pgTable("ticket_processing_logs", {
	id: varchar({ length: 36 }).primaryKey().notNull(),
	ticketId: varchar("ticket_id", { length: 36 }).notNull(),
	originalText: text("original_text").notNull(),
	categoryResult: jsonb("category_result").notNull(),
	draftReply: text("draft_reply"),
	suggestedActions: jsonb("suggested_actions"),
	tone: varchar({ length: 50 }),
	needHumanReview: boolean("need_human_review").default(false).notNull(),
	processingTimeMs: integer("processing_time_ms").notNull(),
	createdAt: timestamp("created_at", { withTimezone: true, mode: 'string' }).defaultNow(),
}, (table) => [
	index("idx_logs_created_at").using("btree", table.createdAt.asc().nullsLast().op("timestamptz_ops")),
	index("idx_logs_need_human_review").using("btree", table.needHumanReview.asc().nullsLast().op("bool_ops")).where(sql`(need_human_review = true)`),
	index("idx_logs_ticket_id").using("btree", table.ticketId.asc().nullsLast().op("text_ops")),
	pgPolicy("ticket_processing_logs_允许公开删除", { as: "permissive", for: "delete", to: ["public"], using: sql`true` }),
	pgPolicy("ticket_processing_logs_允许公开更新", { as: "permissive", for: "update", to: ["public"] }),
	pgPolicy("ticket_processing_logs_允许公开写入", { as: "permissive", for: "insert", to: ["public"] }),
	pgPolicy("ticket_processing_logs_允许公开读取", { as: "permissive", for: "select", to: ["public"] }),
]);
