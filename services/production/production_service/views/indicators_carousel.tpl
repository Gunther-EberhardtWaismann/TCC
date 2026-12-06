% rebase('layout', title=carousel['name'], active='/indicators/carousels', partial=True, kiosk=True, scripts='<script src="%s"></script>' % asset('js/tv.js'))
<div class="tv carousel" id="tv" data-stamp="{{stamp}}" data-stamp-url="{{stamp_url}}" data-shape="{{shape}}" data-every="{{timing['every']}}" data-renew="{{timing['renew']}}" data-offline="{{timing['offline']}}" data-relogin="{{timing['relogin']}}" data-idle="{{timing['idle']}}">
<header class="tv-head">
  <div class="tv-title">
    <h1><span translate="no">{{carousel['name']}}</span></h1>
    <div class="tv-sub"><span>Indicator carousel</span>
      % if len(slides) > 1:
      <span class="slide-dots" role="tablist" aria-label="Slides">
        % for i, s in enumerate(slides):
        <button type="button" class="slide-dot{{' is-on' if i == 0 else ''}}" data-dot="{{i}}" role="tab" aria-selected="{{'true' if i == 0 else 'false'}}" title="{{s['title']}}" aria-label="{{s['title']}}"></button>
        % end
      </span>
      % end
    </div>
  </div>
  <div class="tv-tools">
    <a class="btn sm" href="{{list_path}}" data-no-partial>{{!icon('back')}} <span>Carousels</span></a>
    % if len(slides) > 1:
    <button type="button" class="btn sm icon-only" id="slide-prev" title="Previous slide" aria-label="Previous slide">{{!icon('back')}}</button>
    <button type="button" class="btn sm" id="slide-pause" aria-pressed="false"><span class="slide-pause-on">Pause</span><span class="slide-pause-off">Continue</span></button>
    <button type="button" class="btn sm icon-only" id="slide-next" title="Next slide" aria-label="Next slide">{{!icon('back', 'flip')}}</button>
    % end
    <button type="button" class="btn sm" id="tv-theme" title="Change the theme" aria-label="Change the theme">{{!icon('contrast')}}</button>
    <button type="button" class="btn sm" id="tv-full">{{!icon('maximize')}} <span class="tv-full-on">Full screen</span><span class="tv-full-off">Leave full screen</span></button>
  </div>
  <div class="tv-live" id="tv-live" data-state="ok" role="status" aria-live="polite"><i class="tv-dot" aria-hidden="true"></i><span class="tv-ok">Live</span><span class="tv-off">No connection, trying again</span><span class="tv-at" data-live="at"><span>Updated at</span> <strong>{{updated}}</strong></span></div>
  <div class="tv-time"><div class="tv-clock" id="tv-clock" data-zone="{{zone}}">{{clock}}</div><div class="tv-day" data-live="day">{{day_label}}</div></div>
</header>
% if not slides:
<div class="card"><div class="empty">{{!icon('tv')}}<div>{{'This carousel has no slide you can see.' if hidden else 'This carousel has no slides yet: add them on Administration › Indicator carousels.'}}</div></div></div>
% end
% for i, s in enumerate(slides):
<section class="slide{{' is-active' if i == 0 else ''}}" id="slide-{{s['id']}}" data-slide="{{i}}" data-seconds="{{s['seconds']}}" aria-label="{{s['title']}}"{{!'' if i == 0 else ' hidden'}}>
  <div class="slide-head"><h2>{{s['title']}}</h2>
    <div class="tv-sub" data-live="sub-{{s['id']}}">
      % for chip in s['chips']:
      <span>{{chip}}</span>
      % end
      % for label, values in s['filters']:
      <span class="tv-chip"><span>{{label}}</span>: <span translate="no">{{values}}</span></span>
      % end
    </div>
    % if len(slides) > 1:
    <div class="slide-count"><span>{{i + 1}}</span> / <span>{{len(slides)}}</span></div>
    % end
  </div>
  <div class="slide-body tv-body" data-live="slide-{{s['id']}}">
  % include('partials/carousel_slide', **s['ctx'])
  </div>
  % if len(slides) > 1:
  <div class="slide-timer" aria-hidden="true"><i></i></div>
  % end
</section>
% end
</div>
