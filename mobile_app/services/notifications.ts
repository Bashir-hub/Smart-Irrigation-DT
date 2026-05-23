// notifications.ts
// Push notifications disabled in Expo Go (SDK 53+)
// Enable when using a development build

export async function registerForPushNotifications(): Promise<string | null> {
  console.log('Push notifications not available in Expo Go');
  return null;
}

export async function sendIrrigationAlert(dryZones: number[], summary: string) {}
export async function sendApprovalConfirmation(approvedZones: number[]) {}
export async function sendRejectionConfirmation(rejectedZones: number[]) {}