// constants/theme.ts
// Design tokens for Smart Irrigation Digital Twin

export const Colors = {
  // Primary palette — deep earth + moisture
  background:     '#0A0F0D',   // near-black with green tint
  surface:        '#111A15',   // card background
  surfaceHigh:    '#1A2820',   // elevated surface
  border:         '#1F3028',   // subtle borders

  // Accent colors
  primary:        '#2ECC71',   // irrigation green
  primaryDim:     '#1A7A43',   // muted green
  primaryGlow:    'rgba(46,204,113,0.15)',

  moisture:       '#3498DB',   // moisture blue
  moistureDim:    'rgba(52,152,219,0.15)',

  warning:        '#F39C12',   // amber warning
  warningDim:     'rgba(243,156,18,0.15)',

  danger:         '#E74C3C',   // dry/alert red
  dangerDim:      'rgba(231,76,60,0.15)',

  success:        '#27AE60',   // approved green
  successDim:     'rgba(39,174,96,0.15)',

  // Text
  textPrimary:    '#F0FFF4',   // near-white with green tint
  textSecondary:  '#7FA98A',   // muted green-grey
  textMuted:      '#3D5C47',   // very muted

  // Status colors
  dry:            '#E74C3C',
  ok:             '#2ECC71',
  wet:            '#3498DB',

  // Tab bar
  tabActive:      '#2ECC71',
  tabInactive:    '#3D5C47',
};

export const Spacing = {
  xs:   4,
  sm:   8,
  md:   16,
  lg:   24,
  xl:   32,
  xxl:  48,
};

export const Radius = {
  sm:   8,
  md:   12,
  lg:   16,
  xl:   24,
  full: 999,
};

export const FontSize = {
  xs:   11,
  sm:   13,
  md:   15,
  lg:   18,
  xl:   22,
  xxl:  28,
  hero: 42,
};
