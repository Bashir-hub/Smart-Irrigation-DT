// app/(tabs)/dashboard.tsx
// Live sensor readings dashboard

import React, { useState, useEffect, useCallback } from 'react';
import {
  View, Text, ScrollView, RefreshControl,
  StyleSheet, TouchableOpacity, ActivityIndicator,
} from 'react-native';
import { fetchSensorData, SensorReading } from '../../services/api';
import ZoneCard from '../../components/ZoneCard';
import { Colors, Spacing, Radius, FontSize } from '../../constants/theme';

export default function DashboardScreen() {
  const [data, setData]           = useState<SensorReading | null>(null);
  const [loading, setLoading]     = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError]         = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string>('');

  const load = useCallback(async (isRefresh = false) => {
    try {
      if (isRefresh) setRefreshing(true);
      else setLoading(true);
      setError(null);

      const result = await fetchSensorData();
      console.log('Sensor data:', JSON.stringify(result));
      setData(result);
      
      setLastUpdated(new Date().toLocaleTimeString());
    } catch (e: any) {
      setError(e?.message || 'Failed to fetch sensor data');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    load();
    // Auto-refresh every 60 seconds
    const interval = setInterval(() => load(true), 60000);
    return () => clearInterval(interval);
  }, [load]);

 const getZoneMoisture = (zone: number): number => {
    if (!data) return 0;
    const key = `zone_${zone}_moisture` as keyof SensorReading;
    const value = data[key];
    return typeof value === 'number' ? value : 0;
};
  const getZoneStatus = (moisture: number): 'DRY' | 'OK' | 'WET' => {
    if (moisture < 30) return 'DRY';
    if (moisture > 45) return 'WET';
    return 'OK';
  };

  if (loading) {
    return (
      <View style={styles.centered}>
        <ActivityIndicator size="large" color={Colors.primary} />
        <Text style={styles.loadingText}>Connecting to sensors...</Text>
      </View>
    );
  }

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl
          refreshing={refreshing}
          onRefresh={() => load(true)}
          tintColor={Colors.primary}
        />
      }
    >
      {/* Header */}
      <View style={styles.header}>
        <View>
          <Text style={styles.headerTitle}>GARDEN STATUS</Text>
          <Text style={styles.headerSub}>Digital Twin Dashboard</Text>
        </View>
        <TouchableOpacity style={styles.refreshBtn} onPress={() => load(true)}>
          <Text style={styles.refreshIcon}>↻</Text>
        </TouchableOpacity>
      </View>

      {/* Last updated */}
      <View style={styles.timestampRow}>
        <View style={styles.liveIndicator} />
        <Text style={styles.timestampText}>
          Last updated: {lastUpdated || '—'}
        </Text>
      </View>

      {/* Error */}
      {error && (
        <View style={styles.errorCard}>
          <Text style={styles.errorText}>⚠️ {error}</Text>
        </View>
      )}

      {/* Zone moisture grid */}
      <Text style={styles.sectionTitle}>SOIL MOISTURE BY ZONE</Text>
      <View style={styles.zoneGrid}>
        {[1, 2, 3, 4].map((zone) => {
          const moisture = getZoneMoisture(zone);
          return (
            <ZoneCard
              key={zone}
              zone={zone}
              moisture={moisture}
              status={getZoneStatus(moisture)}
            />
          );
        })}
      </View>

      {/* Climate conditions */}
      {data && (
        <>
          <Text style={styles.sectionTitle}>CLIMATE CONDITIONS</Text>
          <View style={styles.climateGrid}>
            <View style={styles.climateCard}>
              <Text style={styles.climateIcon}>🌡️</Text>
              <Text style={styles.climateLabel}>TEMPERATURE</Text>
              <Text style={styles.climateValue}>{(data.air_temperature ?? 0).toFixed(1)}°C</Text>

            </View>
            <View style={styles.climateCard}>
              <Text style={styles.climateIcon}>💧</Text>
              <Text style={styles.climateLabel}>HUMIDITY</Text>
              <Text style={styles.climateValue}>{(data.humidity ?? 0).toFixed(1)}%</Text>
            </View>
            <View style={styles.climateCard}>
              <Text style={styles.climateIcon}>🌫️</Text>
              <Text style={styles.climateLabel}>DEW POINT</Text>
              <Text style={styles.climateValue}>{(data.dew_point ?? 0).toFixed(1)}°C</Text>

            </View>
          </View>
        </>
      )}

      {/* Summary stats */}
      {data && (
        <>
          <Text style={styles.sectionTitle}>SUMMARY</Text>
          <View style={styles.summaryCard}>
            {[1,2,3,4].map((zone) => {
              const moisture = getZoneMoisture(zone);
              const status = getZoneStatus(moisture);
              const statusColors = {
                DRY: Colors.danger, OK: Colors.primary, WET: Colors.moisture
              };
              return (
                <View key={zone} style={styles.summaryRow}>
                  <Text style={styles.summaryLabel}>Zone {zone}</Text>
                  <View style={styles.summaryBar}>
                    <View style={[
                      styles.summaryFill,
                      { width: `${moisture}%`, backgroundColor: statusColors[status] }
                    ]} />
                  </View>
                  <Text style={[styles.summaryValue, { color: statusColors[status] }]}>
                    {moisture.toFixed(1)}%
                  </Text>
                </View>
              );
            })}
          </View>
        </>
      )}

      <View style={{ height: Spacing.xl }} />
    </ScrollView>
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
    gap: Spacing.md,
  },
  loadingText: {
    color: Colors.textSecondary,
    fontSize: FontSize.sm,
    letterSpacing: 1,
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
  refreshBtn: {
    width: 44,
    height: 44,
    borderRadius: Radius.full,
    backgroundColor: Colors.surfaceHigh,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    borderColor: Colors.border,
  },
  refreshIcon: {
    fontSize: FontSize.xl,
    color: Colors.primary,
    fontWeight: '700',
  },
  timestampRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: Spacing.lg,
    marginBottom: Spacing.md,
    gap: Spacing.xs,
  },
  liveIndicator: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: Colors.primary,
  },
  timestampText: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    letterSpacing: 0.5,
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
  sectionTitle: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '700',
    letterSpacing: 2,
    paddingHorizontal: Spacing.lg,
    marginBottom: Spacing.sm,
    marginTop: Spacing.lg,
  },
  zoneGrid: {
    flexDirection: 'row',
    paddingHorizontal: Spacing.md,
  },
  climateGrid: {
    flexDirection: 'row',
    paddingHorizontal: Spacing.md,
    gap: Spacing.sm,
  },
  climateCard: {
    flex: 1,
    backgroundColor: Colors.surface,
    borderRadius: Radius.lg,
    borderWidth: 1,
    borderColor: Colors.border,
    padding: Spacing.md,
    alignItems: 'center',
  },
  climateIcon: {
    fontSize: 24,
    marginBottom: Spacing.xs,
  },
  climateLabel: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '700',
    letterSpacing: 1,
    marginBottom: 4,
  },
  climateValue: {
    fontSize: FontSize.lg,
    fontWeight: '800',
    color: Colors.textPrimary,
  },
  summaryCard: {
    marginHorizontal: Spacing.lg,
    backgroundColor: Colors.surface,
    borderRadius: Radius.lg,
    borderWidth: 1,
    borderColor: Colors.border,
    padding: Spacing.lg,
    gap: Spacing.md,
  },
  summaryRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.md,
  },
  summaryLabel: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    fontWeight: '600',
    width: 50,
  },
  summaryBar: {
    flex: 1,
    height: 8,
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.full,
    overflow: 'hidden',
  },
  summaryFill: {
    height: '100%',
    borderRadius: Radius.full,
    minWidth: 4,
  },
  summaryValue: {
    fontSize: FontSize.sm,
    fontWeight: '700',
    width: 48,
    textAlign: 'right',
  },
});
