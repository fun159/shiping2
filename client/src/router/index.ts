import { createRouter, createWebHistory } from 'vue-router';


const routes = [
  // {
  //   path: '/',
  //   name: 'main',
  //   component: () => import('../views/mainView.vue'),
  //   meta: {
  //     hideSidebar: true 
  //   }
  // },
  {
    path: '/main',
    name: 'main',
    component: () => import('../views/mainView.vue'),
    meta: {
      hideSidebar: true
    }
  },
  {
    path: '/attendance',
    name: 'attendance',
    component: () => import('../views/attendanceView.vue')
  },
  {
    path: '/front',
    name: 'front',
    component: () => import('../views/frontView.vue')
  },
  {
    path: '/headup',
    name: 'headup',
    component: () => import('../views/headupView.vue')
  },
  {
    path: '/task',
    name: 'task',
    component: () => import('../views/taskView.vue')
  },
  {
    path: '/data',
    name: 'data',
    component: () => import('../views/dataView.vue')
  },
  {
    path: '/week',
    name: 'week',
    component: () => import('../views/weekView.vue')
  },
  {
      path: '/weekly-report',
      name: 'weekly-report',
      component: () => import('../views/WeeklyReportView.vue')
  },
  {
    path: '/classreport',
    name: 'classreport',
    component: () => import('../views/ClassesReportView.vue')
  },
  {
    path: '/classes',
    name: 'classes',
    component: () => import('../views/classView.vue')
  },
  {
    path: '/weeklyreport',
    name: 'weeklyreport',
    component: () => import('../views/WeeklyReportView.vue')
  },
  {
    path: '/classreport',
    name: 'classreport',
    component: () => import('../views/ClassesReportView.vue')
  },
  {
    path: '/personalreport',
    name: 'personalreport',
    component: () => import('../views/PersonalrReportView.vue')
  }

];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;