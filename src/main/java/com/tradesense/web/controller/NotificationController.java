package com.tradesense.web.controller;

import com.tradesense.dao.spring.MiscDao;
import jakarta.servlet.http.HttpSession;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;

/** In-app notification center (order fills, alerts, admin events). */
@Controller
public class NotificationController {

    private final MiscDao miscDao;

    public NotificationController(MiscDao miscDao) {
        this.miscDao = miscDao;
    }

    @GetMapping("/notifications")
    public String notifications(HttpSession session, Model model) {
        Long uid = (Long) session.getAttribute("userId");
        model.addAttribute("title", "Notifications");
        model.addAttribute("notifs", miscDao.notificationsByUser(uid, 100));
        model.addAttribute("unread", miscDao.unreadCount(uid));
        miscDao.markAllRead(uid);
        return "notifications";
    }
}
