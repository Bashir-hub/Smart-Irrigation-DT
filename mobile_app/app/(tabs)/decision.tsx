// app/(tabs)/decision.tsx
// RL irrigation decision screen with approve/reject per zone

import React, { useState, useCallback } from 'react';
import {
  View, Text, ScrollView, TouchableOpacity,
  StyleSheet, ActivityIndicator, Alert,
} from 'react-native';
import {
  fetchIrrigationDecision,
  submitFeedback,
  IrrigationDecision,
  ZoneFeedback,
} from '../../services/api';
import DecisionCard from '../../components/DecisionCard';
//import {
  //sendIrrigationAlert,
  //sendApprovalConfirmation,
  //sendRejectionConfirmation,
//} from '../../services/notifications';
import { Colors, Spacing, Radius, FontSize } from '../../constants/theme';

type UserChoices = Record<number, 'approved' | 'rejected' | null>;

export default function DecisionScreen() {
  const [decision, setDecision]     = useState<IrrigationDecision | null>(null);
  const [loading, setLoading]       = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError]           = useState<string | null>(null);
  const [submitted, setSubmitted]   = useState(false);
  const [userChoices, setUserChoices] = useState<UserChoices>({
    1: null, 2: null, 3: null, 4: null,
  });

  const fetchDecision = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      setSubmitted(false);
      setUserChoices({ 1: null, 2: null, 3: null, 4: null });

      const result = await fetchIrrigationDecision();
      setDecision(result);

      // Send notification for dry zones
      const dryZones = result.zones
        .filter(z => z.status === 'DRY')
        .map(z => z.zone);
      if (dryZones.length > 0) {
        //await sendIrrigationAlert(dryZones, result.summary);
      }
    } catch (e: any) {
      setError(e?.message || 'Failed to fetch irrigation decision');
    } finally {
      setLoading(false);
    }
  }, []);

  const handleChoice = (zone: number, choice: 'approved' | 'rejected') => {
    setUserChoices(prev => ({ ...prev, [zone]: choice }));
  };

  const allZonesDecided = () =>
    decision?.zones.every(z => userChoices[z.zone] !== null) ?? false;

  const handleSubmitAll = async () => {
    if (!decision) return;

    const undecided = decision.zones.filter(z => userChoices[z.zone] === null);
    if (undecided.length > 0) {
      Alert.alert(
        'Incomplete',
        `Please approve or reject all zones before submitting. Missing: Zone ${undecided.map(z => z.zone).join(', ')}`,
        [{ text: 'OK' }]
      );
      return;
    }

    try {
      setSubmitting(true);

      const feedbackPayload: ZoneFeedback[] = decision.zones.map(z => ({
        zone: z.zone,
        decision: userChoices[z.zone] as 'approved' | 'rejected',
        current_moisture: z.current_moisture_pct,
        predicted_moisture: z.predicted_moisture_pct,
        rl_action: z.valve_opening_pct / 100,
      }));

      await submitFeedback(feedbackPayload);

      // Send notifications
      const approved = decision.zones
        .filter(z => userChoices[z.zone] === 'approved')
        .map(z => z.zone);
      const rejected = decision.zones
        .filter(z => userChoices[z.zone] === 'rejected')
        .map(z => z.zone);

      if (approved.length > 0) //await sendApprovalConfirmation(approved);
      if (rejected.length > 0) //await sendRejectionConfirmation(rejected);

      setSubmitted(true);
    } catch (e: any) {
      Alert.alert('Error', e?.message || 'Failed to submit decisions');
    } finally {
      setSubmitting(false);
    }
  };

  // ── Initial state — no decision fetched yet ──────────────────
  if (!decision && !loading) {
    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>IRRIGATION</Text>
          <Text style={styles.headerSub}>RL Agent Decisions</Text>
        </View>

        <View style={styles.centered}>
          <Text style={styles.emptyIcon}>🤖</Text>
          <Text style={styles.emptyTitle}>Run AI Analysis</Text>
          <Text style={styles.emptyText}>
            Fetch the latest sensor data and get zone-wise irrigation recommendations from the RL agent.
          </Text>
          <TouchableOpacity style={styles.fetchBtn} onPress={fetchDecision}>
            <Text style={styles.fetchBtnText}>GET IRRIGATION DECISION</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  }

  // ── Loading ───────────────────────────────────────────────────
  if (loading) {
    return (
      <View style={styles.centered}>
        <ActivityIndicator size="large" color={Colors.primary} />
        <Text style={styles.loadingText}>Running LSTM + RL Agent...</Text>
        <Text style={styles.loadingSubText}>Analysing 4 zones</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView>
        {/* Header */}
        <View style={styles.header}>
          <View>
            <Text style={styles.headerTitle}>IRRIGATION</Text>
            <Text style={styles.headerSub}>RL Agent Decisions</Text>
          </View>
          <TouchableOpacity style={styles.rerunBtn} onPress={fetchDecision}>
            <Text style={styles.rerunText}>↻ Rerun</Text>
          </TouchableOpacity>
        </View>

        {/* Error */}
        {error && (
          <View style={styles.errorCard}>
            <Text style={styles.errorText}>⚠️ {error}</Text>
          </View>
        )}

        {/* Success banner */}
        {submitted && (
          <View style={styles.successBanner}>
            <Text style={styles.successText}>
              ✅ Decisions submitted! Valve commands sent.
            </Text>
          </View>
        )}

        {/* Summary */}
        {decision && (
          <View style={styles.summaryCard}>
            <Text style={styles.summaryIcon}>🤖</Text>
            <Text style={styles.summaryText}>{decision.summary}</Text>
          </View>
        )}

        {/* Zone decision cards */}
        <View style={styles.cardsContainer}>
          {decision?.zones.map(zone => (
            <DecisionCard
              key={zone.zone}
              decision={zone}
              userChoice={userChoices[zone.zone]}
              onApprove={() => handleChoice(zone.zone, 'approved')}
              onReject={() => handleChoice(zone.zone, 'rejected')}
            />
          ))}
        </View>

        <View style={{ height: 100 }} />
      </ScrollView>

      {/* Submit all button */}
      {decision && !submitted && (
        <View style={styles.submitContainer}>
          <TouchableOpacity
            style={[
              styles.submitBtn,
              !allZonesDecided() && styles.submitBtnDisabled,
            ]}
            onPress={handleSubmitAll}
            disabled={submitting || !allZonesDecided()}
          >
            {submitting ? (
              <ActivityIndicator color={Colors.background} size="small" />
            ) : (
              <Text style={styles.submitBtnText}>
                {allZonesDecided()
                  ? 'SUBMIT ALL DECISIONS'
                  : `DECIDE ALL ZONES (${Object.values(userChoices).filter(v => v !== null).length}/4)`}
              </Text>
            )}
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  centered: {
    flex: 1,
    backgroundColor: Colors.background,
    alignItems: 'center',
    justifyContent: 'center',
    padding: Spacing.xl,
    gap: Spacing.md,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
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
  rerunBtn: {
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.md,
    paddingHorizontal: Spacing.md,
    paddingVertical: Spacing.sm,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  rerunText: {
    color: Colors.primary,
    fontWeight: '700',
    fontSize: FontSize.sm,
  },
  emptyIcon: {
    fontSize: 64,
    marginBottom: Spacing.md,
  },
  emptyTitle: {
    fontSize: FontSize.xl,
    fontWeight: '800',
    color: Colors.textPrimary,
    letterSpacing: 1,
  },
  emptyText: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    textAlign: 'center',
    lineHeight: 22,
  },
  fetchBtn: {
    backgroundColor: Colors.primary,
    borderRadius: Radius.lg,
    paddingVertical: Spacing.lg,
    paddingHorizontal: Spacing.xl,
    marginTop: Spacing.md,
  },
  fetchBtnText: {
    fontSize: FontSize.sm,
    fontWeight: '800',
    color: Colors.background,
    letterSpacing: 2,
  },
  loadingText: {
    color: Colors.textPrimary,
    fontSize: FontSize.lg,
    fontWeight: '700',
    letterSpacing: 1,
  },
  loadingSubText: {
    color: Colors.textSecondary,
    fontSize: FontSize.sm,
  },
  errorCard: {
    margin: Spacing.lg,
    backgroundColor: Colors.dangerDim,
    borderRadius: Radius.md,
    padding: Spacing.md,
    borderWidth: 1,
    borderColor: Colors.danger + '40',
  },
  errorText: {
    color: Colors.danger,
    fontSize: FontSize.sm,
  },
  successBanner: {
    margin: Spacing.lg,
    backgroundColor: Colors.successDim,
    borderRadius: Radius.md,
    padding: Spacing.md,
    borderWidth: 1,
    borderColor: Colors.success + '40',
  },
  successText: {
    color: Colors.success,
    fontSize: FontSize.sm,
    fontWeight: '600',
  },
  summaryCard: {
    flexDirection: 'row',
    alignItems: 'center',
    marginHorizontal: Spacing.lg,
    marginBottom: Spacing.md,
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.md,
    padding: Spacing.md,
    gap: Spacing.sm,
    borderWidth: 1,
    borderColor: Colors.border,
  },
  summaryIcon: { fontSize: 20 },
  summaryText: {
    flex: 1,
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    fontWeight: '500',
  },
  cardsContainer: {
    paddingHorizontal: Spacing.lg,
  },
  submitContainer: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    padding: Spacing.lg,
    backgroundColor: Colors.background,
    borderTopWidth: 1,
    borderTopColor: Colors.border,
  },
  submitBtn: {
    backgroundColor: Colors.primary,
    borderRadius: Radius.lg,
    paddingVertical: Spacing.lg,
    alignItems: 'center',
  },
  submitBtnDisabled: {
    backgroundColor: Colors.surfaceHigh,
  },
  submitBtnText: {
    fontSize: FontSize.sm,
    fontWeight: '800',
    color: Colors.background,
    letterSpacing: 2,
  },
});
