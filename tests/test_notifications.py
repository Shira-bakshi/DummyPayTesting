"""Tests for the Notifications page and the unread badge."""

import pytest


@pytest.mark.regression
def test_unreadBadgeMatchesNotificationList(notifications):
    notifications.expectUnreadBadgeToMatchList()
    print(f"[OK] Unread badge and list both show {notifications.getUnreadBadgeCount()} unread.")


@pytest.mark.regression
def test_allAndUnreadFiltersShowMatchingNotifications(notifications):
    notifications.expectUnreadBadgeToMatchList()
    # Count all and unread notifications, then check that each filter shows the right number.
    notifications.selectNotificationsFilter("All")
    totalCount = notifications.notificationRows.count()
    unreadCount = notifications.getUnreadNotificationRows().count()
    print(f"[CHECK] All: {totalCount} notification(s), {unreadCount} unread.")

    notifications.selectNotificationsFilter("Unread")
    notifications.expectNotificationCounts(total=unreadCount, unread=unreadCount)
    print(f"[FILTER] Unread: {unreadCount} row(s).")

    notifications.selectNotificationsFilter("All")
    notifications.expectNotificationCounts(total=totalCount, unread=unreadCount)
    print(f"[FILTER] All: {totalCount} row(s) again.")


@pytest.mark.regression
def test_markAllAsReadHidesUnreadBadge(notifications):
    notifications.expectUnreadBadgeToMatchList()
    if notifications.getUnreadBadgeCount() == 0:
        pytest.skip("The test account has no unread notifications to mark as read.")

    print(f"[ACTION] Marking {notifications.getUnreadBadgeCount()} unread notification(s) as read.")
    notifications.markAllAsRead()
    notifications.expectNoUnreadNotifications()
    print("[OK] No unread notifications left and the badge is hidden.")
