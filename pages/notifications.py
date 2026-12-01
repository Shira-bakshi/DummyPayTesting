"""Notifications page and the unread badge in the main menu."""

import re

from playwright.sync_api import Locator, expect

from pages.basePage import BasePage


class NotificationsPage(BasePage):

    def open(self):
        self.openPath("notifications")

    @property
    def notificationRows(self) -> Locator:
        return self.page.get_by_role("main").get_by_role("listitem")

    def getUnreadNotificationRows(self) -> Locator:
        """An unread notification is a row that has a "Mark read" button."""
        return self.notificationRows.filter(
            has=self.page.get_by_role("button", name="Mark read", exact=True)
        )

    def selectNotificationsFilter(self, label: str) -> None:
        """Select "All" or "Unread". The label may include a count, e.g. "Unread (3)"."""
        filters = self.page.get_by_role("radiogroup", name="Show notifications")
        option = filters.get_by_role("radio", name=re.compile(rf"^{re.escape(label)}(?: \(\d+\))?$"))
        option.click()
        expect(option).to_be_checked()

    def expectNotificationCounts(self, total: int, unread: int) -> None:
        expect(self.notificationRows).to_have_count(total)
        expect(self.getUnreadNotificationRows()).to_have_count(unread)

    @property
    def unreadBadge(self) -> Locator:
        """The unread-count badge next to the link in the main menu."""
        navigation = self.page.get_by_role("navigation", name="Main")
        return navigation.get_by_test_id("unread-badge")

    def getUnreadBadgeCount(self) -> int:
        """The number on the badge. With no unread notifications the badge is hidden, so return 0."""
        badge = self.unreadBadge
        if not badge.is_visible():
            return 0
        return int(badge.inner_text().split()[0])

    def expectUnreadBadgeToMatchList(self) -> None:
        # While loading, both the badge and the list can look empty, so wait for the network to settle first.
        self.page.wait_for_load_state("networkidle")
        expect(self.getUnreadNotificationRows()).to_have_count(self.getUnreadBadgeCount())

    def markAllAsRead(self) -> None:
        self.page.get_by_role("button", name="Mark all as read", exact=True).click()

    def expectNoUnreadNotifications(self) -> None:
        expect(self.unreadBadge).to_be_hidden()
        expect(self.getUnreadNotificationRows()).to_have_count(0)
