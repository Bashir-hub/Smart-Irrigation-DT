// components/DecisionCard.tsx
// RL irrigation decision card with approve/reject buttons

import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { ZoneDecision } from '../services/api';
import { Colors, Spacing, Radius, FontSize } from '../constants/theme';

interface DecisionCardProps {
  decision: ZoneDecision;
  userChoice: 'approved' | 'rejected' | null;
  onApprove: () => void;
  onReject: () => void;
}

const statusConfig = {
  DRY: { color: Colors.danger,   bg: Colors.dangerDim,   label: 'DRY'  },
  OK:  { color: Colors.primary,  bg: Colors.primaryGlow, label: 'OK'   },
  WET: { color: Colors.moisture, bg: Colors.moistureDim, label: 'WET'  },
};

export default function DecisionCard({
  decision,
  userChoice,
  onApprove,
  onReject,
}: DecisionCardProps) {
  const config = statusConfig[decision.status];

  return (
    <View style={[styles.card, { borderColor: config.color + '40' }]}>

      {/* Header */}
      <View style={styles.header}>
        <View style={styles.headerLeft}>
          <Text style={styles.zoneTitle}>ZONE {decision.zone}</Text>
          <View style={[styles.statusBadge, { backgroundColor: config.bg }]}>
            <Text style={[styles.statusText, { color: config.color }]}>
              {config.label}
            </Text>
          </View>
        </View>
        {decision.needs_irrigation && (
          <View style={styles.alertBadge}>
            <Text style={styles.alertText}>ACTION NEEDED</Text>
          </View>
        )}
      </View>

      {/* Moisture info row */}
      <View style={styles.metricsRow}>
        <View style={styles.metric}>
          <Text style={styles.metricLabel}>CURRENT</Text>
          <Text style={[styles.metricValue, { color: Colors.textPrimary }]}>
            {decision.current_moisture_pct.toFixed(1)}%
          </Text>
        </View>
        <View style={styles.metricDivider} />
        <View style={styles.metric}>
          <Text style={styles.metricLabel}>PREDICTED</Text>
          <Text style={[styles.metricValue, { color: config.color }]}>
            {decision.predicted_moisture_pct.toFixed(1)}%
          </Text>
        </View>
        <View style={styles.metricDivider} />
        <View style={styles.metric}>
          <Text style={styles.metricLabel}>TARGET</Text>
          <Text style={[styles.metricValue, { color: Colors.textSecondary }]}>
            {decision.target_moisture_pct.toFixed(1)}%
          </Text>
        </View>
      </View>

      {/* RL recommendation */}
      {decision.needs_irrigation ? (
        <View style={styles.recommendation}>
          <Text style={styles.recLabel}>RL RECOMMENDATION</Text>
          <Text style={styles.recText}>
            Open valve at{' '}
            <Text style={{ color: Colors.warning, fontWeight: '800' }}>
              {decision.valve_opening_pct.toFixed(1)}%
            </Text>
            {' '}· Deficit:{' '}
            <Text style={{ color: Colors.danger }}>
              {decision.moisture_deficit_pct.toFixed(1)}%
            </Text>
          </Text>
        </View>
      ) : (
        <View style={[styles.recommendation, { backgroundColor: Colors.primaryGlow }]}>
          <Text style={[styles.recText, { color: Colors.primary }]}>
            ✅ No irrigation needed
          </Text>
        </View>
      )}

      {/* Approve / Reject buttons */}
      <View style={styles.actions}>
        <TouchableOpacity
          style={[
            styles.actionBtn,
            styles.approveBtn,
            userChoice === 'approved' && styles.approvedActive,
          ]}
          onPress={onApprove}
          activeOpacity={0.8}
        >
          <Text style={[
            styles.actionBtnText,
            userChoice === 'approved' && { color: '#fff' }
          ]}>
            ✓ APPROVE
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[
            styles.actionBtn,
            styles.rejectBtn,
            userChoice === 'rejected' && styles.rejectedActive,
          ]}
          onPress={onReject}
          activeOpacity={0.8}
        >
          <Text style={[
            styles.actionBtnText,
            userChoice === 'rejected' && { color: '#fff' }
          ]}>
            ✗ REJECT
          </Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: Colors.surface,
    borderRadius: Radius.lg,
    borderWidth: 1,
    padding: Spacing.md,
    marginBottom: Spacing.md,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: Spacing.md,
  },
  headerLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.sm,
  },
  zoneTitle: {
    fontSize: FontSize.lg,
    fontWeight: '800',
    color: Colors.textPrimary,
    letterSpacing: 1,
  },
  statusBadge: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: 3,
    borderRadius: Radius.full,
  },
  statusText: {
    fontSize: FontSize.xs,
    fontWeight: '700',
    letterSpacing: 1.5,
  },
  alertBadge: {
    backgroundColor: Colors.dangerDim,
    paddingHorizontal: Spacing.sm,
    paddingVertical: 3,
    borderRadius: Radius.full,
  },
  alertText: {
    fontSize: FontSize.xs,
    color: Colors.danger,
    fontWeight: '700',
    letterSpacing: 1,
  },
  metricsRow: {
    flexDirection: 'row',
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.md,
    padding: Spacing.md,
    marginBottom: Spacing.md,
  },
  metric: {
    flex: 1,
    alignItems: 'center',
  },
  metricLabel: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '600',
    letterSpacing: 1,
    marginBottom: 4,
  },
  metricValue: {
    fontSize: FontSize.lg,
    fontWeight: '800',
  },
  metricDivider: {
    width: 1,
    backgroundColor: Colors.border,
    marginHorizontal: Spacing.xs,
  },
  recommendation: {
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.md,
    padding: Spacing.md,
    marginBottom: Spacing.md,
  },
  recLabel: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '700',
    letterSpacing: 1.5,
    marginBottom: 4,
  },
  recText: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  actions: {
    flexDirection: 'row',
    gap: Spacing.sm,
  },
  actionBtn: {
    flex: 1,
    paddingVertical: Spacing.md,
    borderRadius: Radius.md,
    alignItems: 'center',
    borderWidth: 1.5,
  },
  approveBtn: {
    borderColor: Colors.success,
    backgroundColor: Colors.successDim,
  },
  rejectBtn: {
    borderColor: Colors.danger,
    backgroundColor: Colors.dangerDim,
  },
  approvedActive: {
    backgroundColor: Colors.success,
  },
  rejectedActive: {
    backgroundColor: Colors.danger,
  },
  actionBtnText: {
    fontSize: FontSize.sm,
    fontWeight: '800',
    color: Colors.textSecondary,
    letterSpacing: 1.5,
  },
});
