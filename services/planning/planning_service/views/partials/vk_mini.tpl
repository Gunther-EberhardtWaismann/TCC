% dt = disc_label(c['material'])
<button type="button" class="vk {{'vk-exo' if c['classification'] == config.CLASS_EXOTIC else 'vk-run'}} st-{{c['status']}}" data-id="{{c['id']}}" data-pn="{{c['material']}}"{{!(' data-dt="%s"' % dt) if dt else ''}} aria-label="{{c['material']}} {{c['card_no']}}/{{c['cards_total']}}{{(' · ' + i18n.translate('Disc ' + dt)) if dt else ''}}">
  <i class="vk-bar"></i><span class="vk-card"></span>{{!('<i class="vk-dt vk-dt-%s" aria-hidden="true">%s</i>' % (dt.lower().replace('/', ''), dt)) if dt else ''}}
</button>
