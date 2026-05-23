// app/(tabs)/settings.tsx
// Settings screen — API config, notifications, about

import React, { useState, useEffect } from 'react';
import {
  View, Text, ScrollView, StyleSheet,
  TouchableOpacity, Switch, TextInput, Alert,
} from 'react-native';
import { Colors, Spacing, Radius, FontSize } from '../../constants/theme';
import { API_BASE_URL, checkHealth } from '../../services/api';
import { registerForPushNotifications } from '../../services/notifications';

export default function SettingsScreen() {
  const [notificationsEnabled, setNotificationsEnabled] = useState(false);
  const [pushToken, setPushToken]   = useState<string | null>(null);
  const [apiStatus, setApiStatus]   = useState<'unknown' | 'ok' | 'error'>('unknown');
  const [checking, setChecking]     = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(true);

  const handleEnableNotifications = async () => {
    const token = await registerForPushNotifications();
    if (token) {
      setPushToken(token);
      setNotificationsEnabled(true);
      Alert.alert('✅ Notifications Enabled', 'You will receive irrigation alerts.');
    } else {
      Alert.alert('Permission Denied', 'Please enable notifications in your device settings.');
    }
  };

  const handleCheckApi = async () => {
    try {
      setChecking(true);
      await checkHealth();
      setApiStatus('ok');
    } catch {
      setApiStatus('error');
    } finally {
      setChecking(false);
    }
  };

  useEffect(() => {
    handleCheckApi();
  }, []);

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>SETTINGS</Text>
        <Text style={styles.headerSub}>System Configuration</Text>
      </View>

      {/* API Connection */}
      <Text style={styles.sectionTitle}>API CONNECTION</Text>
      <View style={styles.card}>
        <View style={styles.settingRow}>
          <Text style={styles.settingLabel}>Backend URL</Text>
          <Text style={styles.settingValue} numberOfLines={1}>{API_BASE_URL}</Text>
        </View>
        <View style={styles.divider} />
        <View style={styles.settingRow}>
          <Text style={styles.settingLabel}>API Status</Text>
          <View style={styles.statusRow}>
            <View style={[
              styles.statusDot,
              { backgroundColor: apiStatus === 'ok' ? Colors.success : apiStatus === 'error' ? Colors.danger : Colors.warning }
            ]} />
            <Text style={[
              styles.statusText,
              { color: apiStatus === 'ok' ? Colors.success : apiStatus === 'error' ? Colors.danger : Colors.warning }
            ]}>
              {apiStatus === 'ok' ? 'Connected' : apiStatus === 'error' ? 'Disconnected' : 'Unknown'}
            </Text>
          </View>
        </View>
        <View style={styles.divider} />
        <TouchableOpacity style={styles.actionBtn} onPress={handleCheckApi}>
          <Text style={styles.actionBtnText}>
            {checking ? 'Checking...' : '↻ Test Connection'}
          </Text>
        </TouchableOpacity>
      </View>

      {/* Notifications */}
      <Text style={styles.sectionTitle}>NOTIFICATIONS</Text>
      <View style={styles.card}>
        <View style={styles.settingRow}>
          <View style={styles.settingInfo}>
            <Text style={styles.settingLabel}>Push Notifications</Text>
            <Text style={styles.settingHint}>Irrigation alerts on your device</Text>
          </View>
          <Switch
            value={notificationsEnabled}
            onValueChange={notificationsEnabled ? () => setNotificationsEnabled(false) : handleEnableNotifications}
            trackColor={{ false: Colors.surfaceHigh, true: Colors.primaryDim }}
            thumbColor={notificationsEnabled ? Colors.primary : Colors.textMuted}
          />
        </View>

        {pushToken && (
          <>
            <View style={styles.divider} />
            <View style={styles.tokenRow}>
              <Text style={styles.tokenLabel}>Push Token</Text>
              <Text style={styles.tokenValue} numberOfLines={1}>{pushToken}</Text>
            </View>
          </>
        )}
      </View>

      {/* App behaviour */}
      <Text style={styles.sectionTitle}>BEHAVIOUR</Text>
      <View style={styles.card}>
        <View style={styles.settingRow}>
          <View style={styles.settingInfo}>
            <Text style={styles.settingLabel}>Auto Refresh Dashboard</Text>
            <Text style={styles.settingHint}>Refresh sensor data every 60s</Text>
          </View>
          <Switch
            value={autoRefresh}
            onValueChange={setAutoRefresh}
            trackColor={{ false: Colors.surfaceHigh, true: Colors.primaryDim }}
            thumbColor={autoRefresh ? Colors.primary : Colors.textMuted}
          />
        </View>
      </View>

      {/* System info */}
      <Text style={styles.sectionTitle}>SYSTEM INFO</Text>
      <View style={styles.card}>
        {[
          { label: 'LSTM Model',    value: 'lstm_soil_predictor.keras' },
          { label: 'RL Agent',      value: 'SAC (final_sac_irrigation)' },
          { label: 'Zones',         value: '4 zones' },
          { label: 'Target Moisture', value: '35%' },
          { label: 'Lookback',      value: '24 timesteps' },
          { label: 'App Version',   value: 'v1.0.0' },
        ].map((item, i, arr) => (
          <React.Fragment key={item.label}>
            <View style={styles.settingRow}>
              <Text style={styles.settingLabel}>{item.label}</Text>
              <Text style={styles.settingValue}>{item.value}</Text>
            </View>
            {i < arr.length - 1 && <View style={styles.divider} />}
          </React.Fragment>
        ))}
      </View>

      {/* About */}
      <View style={styles.aboutCard}>
        <Text style={styles.aboutEmoji}>🌱</Text>
        <Text style={styles.aboutTitle}>Smart Irrigation Digital Twin</Text>
        <Text style={styles.aboutText}>
          An AI-powered irrigation system using LSTM soil moisture prediction and SAC Reinforcement Learning for intelligent zone-wise irrigation control.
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
  sectionTitle: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '700',
    letterSpacing: 2,
    paddingHorizontal: Spacing.lg,
    marginBottom: Spacing.sm,
    marginTop: Spacing.lg,
  },
  card: {
    marginHorizontal: Spacing.lg,
    backgroundColor: Colors.surface,
    borderRadius: Radius.lg,
    borderWidth: 1,
    borderColor: Colors.border,
    overflow: 'hidden',
  },
  settingRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: Spacing.md,
  },
  settingInfo: {
    flex: 1,
    marginRight: Spacing.md,
  },
  settingLabel: {
    fontSize: FontSize.sm,
    color: Colors.textPrimary,
    fontWeight: '600',
  },
  settingHint: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    marginTop: 2,
  },
  settingValue: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    maxWidth: 160,
    textAlign: 'right',
  },
  divider: {
    height: 1,
    backgroundColor: Colors.border,
    marginHorizontal: Spacing.md,
  },
  statusRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.xs,
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
  },
  statusText: {
    fontSize: FontSize.sm,
    fontWeight: '700',
  },
  actionBtn: {
    padding: Spacing.md,
    alignItems: 'center',
  },
  actionBtnText: {
    color: Colors.primary,
    fontSize: FontSize.sm,
    fontWeight: '700',
  },
  tokenRow: {
    padding: Spacing.md,
    gap: 4,
  },
  tokenLabel: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    fontWeight: '600',
    letterSpacing: 1,
  },
  tokenValue: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    fontFamily: 'monospace',
  },
  aboutCard: {
    margin: Spacing.lg,
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.lg,
    padding: Spacing.xl,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: Colors.border,
    gap: Spacing.sm,
  },
  aboutEmoji: {
    fontSize: 40,
  },
  aboutTitle: {
    fontSize: FontSize.md,
    fontWeight: '800',
    color: Colors.textPrimary,
    textAlign: 'center',
  },
  aboutText: {
    fontSize: FontSize.sm,
    color: Colors.textSecondary,
    textAlign: 'center',
    lineHeight: 22,
  },
});
