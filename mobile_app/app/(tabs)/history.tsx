// app/(tabs)/history.tsx
// Irrigation history and feedback log

import React, { useState } from 'react';
import {
  View, Text, ScrollView, StyleSheet,
  TouchableOpacity,
} from 'react-native';
import { Colors, Spacing, Radius, FontSize } from '../../constants/theme';

// Mock history data — replace with Supabase fetch in next iteration
const MOCK_HISTORY = [
  {
    id: 1,
    timestamp: '2026-04-09 14:32',
    zones: [
      { zone: 1, decision: 'approved', moisture: 22.4, predicted: 19.1, action: 78.2 },
      { zone: 2, decision: 'rejected', moisture: 38.5, predicted: 36.0, action: 0 },
      { zone: 3, decision: 'approved', moisture: 21.0, predicted: 18.5, action: 85.0 },
      { zone: 4, decision: 'rejected', moisture: 41.2, predicted: 39.8, action: 0 },
    ],
    summary: '2 zones irrigated',
  },
  {
    id: 2,
    timestamp: '2026-04-09 08:15',
    zones: [
      { zone: 1, decision: 'approved', moisture: 18.2, predicted: 15.0, action: 92.5 },
      { zone: 2, decision: 'approved', moisture: 20.1, predicted: 17.3, action: 88.0 },
      { zone: 3, decision: 'rejected', moisture: 35.0, predicted: 33.5, action: 0 },
      { zone: 4, decision: 'approved', moisture: 17.8, predicted: 14.2, action: 91.0 },
    ],
    summary: '3 zones irrigated',
  },
];

export default function HistoryScreen() {
  const [expanded, setExpanded] = useState<number | null>(null);

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>HISTORY</Text>
        <Text style={styles.headerSub}>Irrigation Log</Text>
      </View>

      {/* Stats row */}
      <View style={styles.statsRow}>
        <View style={styles.statCard}>
          <Text style={styles.statValue}>{MOCK_HISTORY.length}</Text>
          <Text style={styles.statLabel}>SESSIONS</Text>
        </View>
        <View style={styles.statCard}>
          <Text style={[styles.statValue, { color: Colors.success }]}>
            {MOCK_HISTORY.flatMap(h => h.zones).filter(z => z.decision === 'approved').length}
          </Text>
          <Text style={styles.statLabel}>APPROVED</Text>
        </View>
        <View style={styles.statCard}>
          <Text style={[styles.statValue, { color: Colors.danger }]}>
            {MOCK_HISTORY.flatMap(h => h.zones).filter(z => z.decision === 'rejected').length}
          </Text>
          <Text style={styles.statLabel}>REJECTED</Text>
        </View>
      </View>

      {/* History list */}
      <Text style={styles.sectionTitle}>RECENT SESSIONS</Text>

      {MOCK_HISTORY.map((session) => (
        <TouchableOpacity
          key={session.id}
          style={styles.sessionCard}
          onPress={() => setExpanded(expanded === session.id ? null : session.id)}
          activeOpacity={0.8}
        >
          {/* Session header */}
          <View style={styles.sessionHeader}>
            <View>
              <Text style={styles.sessionTime}>{session.timestamp}</Text>
              <Text style={styles.sessionSummary}>{session.summary}</Text>
            </View>
            <Text style={styles.expandIcon}>
              {expanded === session.id ? '▲' : '▼'}
            </Text>
          </View>

          {/* Zone breakdown — expanded */}
          {expanded === session.id && (
            <View style={styles.zoneBreakdown}>
              <View style={styles.divider} />
              {session.zones.map((z) => (
                <View key={z.zone} style={styles.zoneRow}>
                  <Text style={styles.zoneLabel}>Zone {z.zone}</Text>

                  <View style={styles.zoneMetrics}>
                    <Text style={styles.zoneMetric}>
                      {z.moisture.toFixed(1)}% → {z.predicted.toFixed(1)}%
                    </Text>
                  </View>

                  <View style={[
                    styles.decisionBadge,
                    z.decision === 'approved'
                      ? styles.approvedBadge
                      : styles.rejectedBadge
                  ]}>
                    <Text style={[
                      styles.decisionText,
                      { color: z.decision === 'approved' ? Colors.success : Colors.danger }
                    ]}>
                      {z.decision === 'approved' ? '✓ APPROVED' : '✗ REJECTED'}
                    </Text>
                  </View>
                </View>
              ))}
            </View>
          )}
        </TouchableOpacity>
      ))}

      {/* Note about real data */}
      <View style={styles.noteCard}>
        <Text style={styles.noteText}>
          📊 History will load from Supabase once irrigation sessions are logged via the Irrigate tab.
        </Text>
      </View>

      <View style={{ height: Spacing.xl }} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  header: {
    padding: Spacing.lg,
    paddingTop: Spacing.xxl,
  },
  headerTitle: {
    fontSize: FontSize.xxl,
    fontWeight: '900',
    color: Colors.textPrimary,
    letterSpacing: 3,
  },
  headerSub: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    letterSpacing: 1,
    marginTop: 2,
  },
  statsRow: {
    flexDirection: 'row',
    paddingHorizontal: Spacing.lg,
    gap: Spacing.sm,
    marginBottom: Spacing.lg,
  },
  statCard: {
    flex: 1,
    backgroundColor: Colors.surface,
    borderRadius: Radius.lg,
    borderWidth: 1,
    borderColor: Colors.border,
    padding: Spacing.md,
    alignItems: 'center',
  },
  statValue: {
    fontSize: FontSize.xxl,
    fontWeight: '900',
    color: Colors.textPrimary,
  },
  statLabel: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '700',
    letterSpacing: 1.5,
    marginTop: 2,
  },
  sectionTitle: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '700',
    letterSpacing: 2,
    paddingHorizontal: Spacing.lg,
    marginBottom: Spacing.sm,
  },
  sessionCard: {
    marginHorizontal: Spacing.lg,
    marginBottom: Spacing.sm,
    backgroundColor: Colors.surface,
    borderRadius: Radius.lg,
    borderWidth: 1,
    borderColor: Colors.border,
    padding: Spacing.md,
  },
  sessionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  sessionTime: {
    fontSize: FontSize.sm,
    color: Colors.textPrimary,
    fontWeight: '700',
  },
  sessionSummary: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    marginTop: 2,
  },
  expandIcon: {
    color: Colors.textMuted,
    fontSize: FontSize.sm,
  },
  divider: {
    height: 1,
    backgroundColor: Colors.border,
    marginVertical: Spacing.sm,
  },
  zoneBreakdown: {
    gap: Spacing.sm,
  },
  zoneRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.sm,
  },
  zoneLabel: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    fontWeight: '600',
    width: 50,
  },
  zoneMetrics: {
    flex: 1,
  },
  zoneMetric: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
  },
  decisionBadge: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: 3,
    borderRadius: Radius.full,
  },
  approvedBadge: {
    backgroundColor: Colors.successDim,
  },
  rejectedBadge: {
    backgroundColor: Colors.dangerDim,
  },
  decisionText: {
    fontSize: FontSize.xs,
    fontWeight: '700',
    letterSpacing: 0.5,
  },
  noteCard: {
    margin: Spacing.lg,
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.md,
    padding: Spacing.md,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  noteText: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    lineHeight: 18,
  },
});
