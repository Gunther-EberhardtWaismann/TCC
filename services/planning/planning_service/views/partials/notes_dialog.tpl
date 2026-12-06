% reasons = get('reasons', [])
% placeholder = get('placeholder', 'For example: raw material missing, machine stopped, the reason of a delay…')
<dialog id="notes-dialog" class="wide notes-dialog" aria-labelledby="notes-title">
  <div class="dlg-head"><div style="flex:1"><h3 id="notes-title" data-notes-title>Notes</h3><div class="muted small" data-notes-sub></div></div><button type="button" class="btn transparent icon-only sm" data-close-dialog aria-label="Close">{{!icon('x')}}</button></div>
  <div class="dlg-body">
    <div data-notes-extra></div>
    <div hidden data-note-reasons>
      % for key, label in reasons:
      <span data-reason="{{key}}">{{label}}</span>
      % end
    </div>
    <ol class="notes-list" data-notes-list aria-live="polite"></ol>
    <p class="muted small" data-notes-empty hidden>No notes yet.</p>
    <p class="muted small" data-notes-loading hidden>Loading…</p>
    % if get('can_write', False):
    <form class="notes-form" data-notes-form>
      % if reasons:
      <div class="field"><label for="note-reason">Reason</label><select id="note-reason" name="reason"><option value="">No reason</option>
        % for key, label in reasons:
        <option value="{{key}}">{{label}}</option>
        % end
      </select></div>
      % end
      <div class="field"><label for="note-text">Note</label><textarea id="note-text" name="text" rows="3" maxlength="{{parameter('schedule.note_length')}}" required placeholder="{{placeholder}}"></textarea></div>
      <div class="form-actions"><button type="button" class="btn transparent" data-notes-cancel hidden>Cancel editing</button><button class="btn emphasized" type="submit" data-notes-save>{{!icon('check')}} <span data-notes-save-label>Add note</span></button></div>
    </form>
    % else:
    <p class="muted small">{{get('read_hint', 'You can read the notes but not write them.')}}</p>
    % end
  </div>
  <div class="dlg-foot"><button type="button" class="btn" data-close-dialog>Close</button></div>
</dialog>
<script src="{{asset('js/notes.js')}}"></script>
