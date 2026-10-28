def open_observation(page, kind):
    direct = page.locator('[data-action=observation][data-id='+kind+']')
    if direct.count():
        direct.first.click()
        return
    group = {'appetite':'diet','water':'diet','stool':'elimination','urine':'elimination','vomit':'vomit','energy':'energy'}[kind]
    page.locator('[data-action=observationGroup][data-id='+group+']').first.click()
    if kind in ('appetite','water','stool','urine'):
        page.locator('[data-action=observation][data-id='+kind+']').first.click()
