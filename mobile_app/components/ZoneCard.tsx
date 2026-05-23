// components/ZoneCard.tsx
// Reusable zone status card for dashboard

import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Colors, Spacing, Radius, FontSize } from '../constants/theme';

interface ZoneCardProps {
  zone: number;
  moisture: number;
  status?: 'DRY' | 'OK' | 'WET';
  showLabel?: boolean;
}

const statusConfig = {
  DRY: { color: Colors.danger,  bg: Colors.dangerDim,  icon: '🏜️', label: 'DRY'  },
  OK:  { color: Colors.primary, bg: Colors.primaryGlow, icon: '✅', label: 'OK'   },
  WET: { color: Colors.moisture, bg: Colors.moistureDim, icon: '💧', label: 'WET' },
};

export default function ZoneCard({ zone, moisture, status = 'OK', showLabel = true }: ZoneCardProps) {
  const config = statusConfig[status];
  const fillHeight = `${Math.min(moisture, 100)}%`;

  return (
    <View style={[styles.card, { borderColor: config.color + '40' }]}>
      {/* Zone label */}
      <Text style={styles.zoneLabel}>ZONE {zone}</Text>

      {/* Moisture bar */}
      <View style={styles.barContainer}>
        <View style={styles.barTrack}>
          <View
            style={[
              styles.barFill,
              { height: fillHeight, backgroundColor: config.color },
            ]}
          />
        </View>
      </View>

      {/* Moisture value */}
      <Text style={[styles.moistureValue, { color: config.color }]}>
        {moisture.toFixed(1)}%
      </Text>

      {/* Status badge */}
      {showLabel && (
        <View style={[styles.badge, { backgroundColor: config.bg }]}>
          <Text style={styles.badgeIcon}>{config.icon}</Text>
          <Text style={[styles.badgeText, { color: config.color }]}>
            {config.label}
          </Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: Colors.surface,
    borderRadius: Radius.lg,
    borderWidth: 1,
    padding: Spacing.md,
    alignItems: 'center',
    flex: 1,
    margin: Spacing.xs,
  },
  zoneLabel: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    fontWeight: '700',
    letterSpacing: 1.5,
    marginBottom: Spacing.sm,
  },
  barContainer: {
    height: 80,
    justifyContent: 'flex-end',
    marginBottom: Spacing.sm,
  },
  barTrack: {
    width: 28,
    height: 80,
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.full,
    overflow: 'hidden',
    justifyContent: 'flex-end',
  },
  barFill: {
    width: '100%',
    borderRadius: Radius.full,
    minHeight: 4,
  },
  moistureValue: {
    fontSize: FontSize.lg,
    fontWeight: '800',
    marginBottom: Spacing.xs,
  },
  badge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: Spacing.sm,
    paddingVertical: 3,
    borderRadius: Radius.full,
    gap: 4,
  },
  badgeIcon: {
    fontSize: 10,
  },
  badgeText: {
    fontSize: FontSize.xs,
    fontWeight: '700',
    letterSpacing: 1,
  },
});
