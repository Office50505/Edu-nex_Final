const Order = require('../models/Order');

const SUBSCRIPTION_HISTORY_STATUSES = new Set([
  '1rs trial',
  'trial',
  'active',
  'subscribed',
  'cancelled',
  'expired',
  'paused',
]);
const PAID_ACCESS_ORDER_TYPES = [
  'trial_charge',
  'mandate_setup',
  'subscription_charge',
  'one_time_access',
];

function hasTrialHistoryMarker(subscription, user = {}) {
  const subscriptionStatus = String(subscription?.status || '').trim().toLowerCase();
  const userStatus = String(user?.subscriptionStatus || '').trim().toLowerCase();

  return Boolean(
    subscription?.trialStartedAt
    || ['trial', '1rs trial'].includes(subscriptionStatus)
    || ['trial', '1rs trial'].includes(userStatus)
  );
}

function hasSubscriptionHistoryMarker(subscription, user = {}) {
  const subscriptionStatus = String(subscription?.status || '').trim().toLowerCase();
  const userStatus = String(user?.subscriptionStatus || '').trim().toLowerCase();

  return Boolean(
    hasTrialHistoryMarker(subscription, user)
    || SUBSCRIPTION_HISTORY_STATUSES.has(subscriptionStatus)
    || SUBSCRIPTION_HISTORY_STATUSES.has(userStatus)
    || subscription?.currentPeriodStart
    || subscription?.currentPeriodEnd
    || subscription?.cancelledAt
    || subscription?.razorpaySubscriptionId
    || subscription?.phonePeSubscriptionId
    || subscription?.phonePeMandateId
  );
}

async function hasUsedIntroTrial(userId, subscription, user = {}, orderModel = Order) {
  // The introductory price is for first-time paying accounts. Expiry or
  // cancellation ends access, but it must never make that account new again.
  if (hasSubscriptionHistoryMarker(subscription, user)) return true;

  return Boolean(await orderModel.exists({
    user: userId,
    orderType: { $in: PAID_ACCESS_ORDER_TYPES },
    status: 'paid',
  }));
}

module.exports = { hasTrialHistoryMarker, hasSubscriptionHistoryMarker, hasUsedIntroTrial };
