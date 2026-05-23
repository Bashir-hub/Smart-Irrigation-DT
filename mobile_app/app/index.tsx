// app/index.tsx
// Welcome / Splash screen

import React, { useEffect, useRef } from 'react';
import {
  View, Text, TouchableOpacity, StyleSheet,
  Animated, Dimensions, StatusBar,
} from 'react-native';
import { router } from 'expo-router';
import { Colors, Spacing, Radius, FontSize } from '../constants/theme';

const { width, height } = Dimensions.get('window');

export default function WelcomeScreen() {
  const fadeAnim   = useRef(new Animated.Value(0)).current;
  const slideAnim  = useRef(new Animated.Value(40)).current;
  const scaleAnim  = useRef(new Animated.Value(0.8)).current;
  const pulseAnim  = useRef(new Animated.Value(1)).current;

 // REPLACE this entire useEffect
useEffect(() => {
  Animated.parallel([
    Animated.timing(fadeAnim,  { toValue: 1, duration: 900, useNativeDriver: true }),
    Animated.timing(slideAnim, { toValue: 0, duration: 900, useNativeDriver: true }),
    Animated.timing(scaleAnim, { toValue: 1, duration: 700, useNativeDriver: true }),
  ]).start();

  // Pulse the logo
  Animated.loop(
    Animated.sequence([
      Animated.timing(pulseAnim, { toValue: 1.08, duration: 1800, useNativeDriver: true }),
      Animated.timing(pulseAnim, { toValue: 1.00, duration: 1800, useNativeDriver: true }),
    ])
  ).start();
}, []);

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor={Colors.background} />

      {/* Background grid pattern */}
      <View style={styles.gridOverlay} pointerEvents="none">
        {Array.from({ length: 8 }).map((_, i) => (
          <View key={i} style={[styles.gridLine, { top: (height / 8) * i }]} />
        ))}
      </View>

      {/* Main content */}
      <Animated.View style={[
        styles.content,
        { opacity: fadeAnim, transform: [{ translateY: slideAnim }] }
      ]}>

        {/* Logo */}
        <Animated.View style={[styles.logoContainer, { transform: [{ scale: scaleAnim }, { scale: pulseAnim }] }]}>
          <View style={styles.logoOuter}>
            <View style={styles.logoInner}>
              <Text style={styles.logoEmoji}>🌱</Text>
            </View>
          </View>
          {/* Glow rings */}
          <View style={[styles.glowRing, { width: 110, height: 110, opacity: 0.3 }]} />
          <View style={[styles.glowRing, { width: 150, height: 150, opacity: 0.15 }]} />
        </Animated.View>

        {/* Title */}
        <Text style={styles.title}>SMART</Text>
        <Text style={styles.titleAccent}>IRRIGATION</Text>
        <Text style={styles.subtitle}>Digital Twin System</Text>

        {/* Tagline */}
        <View style={styles.taglineContainer}>
          <View style={styles.taglineLine} />
          <Text style={styles.tagline}>AI-Powered · Zone Control · Real-Time</Text>
          <View style={styles.taglineLine} />
        </View>

        {/* Feature pills */}
        <View style={styles.pillsRow}>
          {['LSTM Prediction', 'RL Agent', '4-Zone Control'].map((label) => (
            <View key={label} style={styles.pill}>
              <Text style={styles.pillText}>{label}</Text>
            </View>
          ))}
        </View>
      </Animated.View>

      {/* CTA Button */}
      <Animated.View style={[styles.btnContainer, { opacity: fadeAnim }]}>
        <TouchableOpacity
          style={styles.enterBtn}
          onPress={() => router.replace('/(tabs)/dashboard')}
          activeOpacity={0.85}
        >
          <Text style={styles.enterBtnText}>ENTER SYSTEM</Text>
          <Text style={styles.enterBtnArrow}>→</Text>
        </TouchableOpacity>

        <Text style={styles.versionText}>v1.0.0 · Digital Twin</Text>
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
    justifyContent: 'space-between',
    paddingVertical: Spacing.xxl,
  },
  gridOverlay: {
    position: 'absolute',
    width: '100%',
    height: '100%',
  },
  gridLine: {
    position: 'absolute',
    width: '100%',
    height: 1,
    backgroundColor: Colors.border,
    opacity: 0.5,
  },
  content: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: Spacing.xl,
  },
  logoContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: Spacing.xl,
    width: 150,
    height: 150,
  },
  logoOuter: {
    width: 90,
    height: 90,
    borderRadius: 45,
    backgroundColor: Colors.primaryGlow,
    borderWidth: 2,
    borderColor: Colors.primary + '60',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 1,
  },
  logoInner: {
    width: 68,
    height: 68,
    borderRadius: 34,
    backgroundColor: Colors.surfaceHigh,
    alignItems: 'center',
    justifyContent: 'center',
  },
  logoEmoji: {
    fontSize: 36,
  },
  glowRing: {
    position: 'absolute',
    borderRadius: 999,
    borderWidth: 1,
    borderColor: Colors.primary,
  },
  title: {
    fontSize: FontSize.hero,
    fontWeight: '900',
    color: Colors.textPrimary,
    letterSpacing: 8,
    lineHeight: FontSize.hero,
  },
  titleAccent: {
    fontSize: FontSize.hero,
    fontWeight: '900',
    color: Colors.primary,
    letterSpacing: 8,
    lineHeight: FontSize.hero + 8,
  },
  subtitle: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    letterSpacing: 3,
    marginTop: Spacing.sm,
    marginBottom: Spacing.xl,
  },
  taglineContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.sm,
    marginBottom: Spacing.xl,
  },
  taglineLine: {
    flex: 1,
    height: 1,
    backgroundColor: Colors.border,
  },
  tagline: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    letterSpacing: 1,
  },
  pillsRow: {
    flexDirection: 'row',
    gap: Spacing.sm,
    flexWrap: 'wrap',
    justifyContent: 'center',
  },
  pill: {
    backgroundColor: Colors.surfaceHigh,
    borderRadius: Radius.full,
    borderWidth: 1,
    borderColor: Colors.border,
    paddingHorizontal: Spacing.md,
    paddingVertical: Spacing.xs,
  },
  pillText: {
    fontSize: FontSize.xs,
    color: Colors.textSecondary,
    fontWeight: '600',
    letterSpacing: 0.5,
  },
  btnContainer: {
    paddingHorizontal: Spacing.xl,
    alignItems: 'center',
    gap: Spacing.md,
  },
  enterBtn: {
    width: '100%',
    backgroundColor: Colors.primary,
    borderRadius: Radius.lg,
    paddingVertical: Spacing.lg,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: Spacing.md,
  },
  enterBtnText: {
    fontSize: FontSize.md,
    fontWeight: '800',
    color: Colors.background,
    letterSpacing: 3,
  },
  enterBtnArrow: {
    fontSize: FontSize.lg,
    color: Colors.background,
    fontWeight: '800',
  },
  versionText: {
    fontSize: FontSize.xs,
    color: Colors.textMuted,
    letterSpacing: 1,
  },
});
