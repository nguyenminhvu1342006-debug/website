import { test, expect } from '@playwright/test';

test('early check-in cannot start an examination until the scheduled time', async ({ page }) => {
  await page.clock.install({ time: new Date('2030-05-01T13:59:00+07:00') });
  const appointment = {
    id: 999, date: '2030-05-01', time: '14:00', starts_at: '2030-05-01T14:00:00+07:00',
    status: 'Checked-in', patient_info: { user_id: 999, patient_code: 'A0000999', full_name: 'Early Arrival Patient' },
    has_medical_record: false, medical_record_id: null,
  };
  await page.route('**/api/doctor/dashboard/', async (route) => {
    const response = await route.fetch();
    const data = await response.json();
    await route.fulfill({ json: { ...data, next_appointment: appointment, today_appointments: [appointment] } });
  });
  await page.route(/\/api\/doctor\/appointments\/\?/, (route) => route.fulfill({ json: [appointment] }));
  await page.goto('/login');
  await page.locator('input').first().fill('dr.jane');
  await page.locator('input[type=password]').fill('ClinicDemo2026!');
  await page.getByRole('button', { name: 'Sign In' }).click();
  await expect(page.getByRole('button', { name: /Bắt đầu khám ngay/ })).toBeDisabled();
  await page.getByText('My Schedule', { exact: true }).first().click();
  const examine = page.getByRole('button', { name: 'Khám bệnh', exact: true });
  await expect(examine).toBeDisabled();
  await page.clock.fastForward(61000);
  await expect(examine).toBeEnabled();
  await examine.click();
  await expect(page.getByRole('dialog')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Hoàn thành khám & Lưu bệnh án' })).toBeEnabled();
});
