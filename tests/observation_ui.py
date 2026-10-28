def open_observation(page, kind):
    direct = page.locator('[data-action=observation][data-id='+kind+']')
    if direct.count():
        direct.first.click()
        return
    group = {'appetite':'diet','water':'diet','stool':'elimination','urine':'elimination','vomit':'vomit','energy':'vomit'}[kind]
    page.locator('[data-action=observationGroup][data-id='+group+']').first.click()
    # Every group is a one-sheet batch; the single-item form is linked at the bottom.
    page.locator('[data-action=observation][data-id='+kind+']').first.click()
