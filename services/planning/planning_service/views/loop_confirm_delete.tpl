% rebase('layout', title='Delete loop', active='/loops')
<div class="page-header"><div class="grow"><div class="breadcrumbs"><a href="/loops">Loops</a> › Delete</div><h1>Delete loop {{loop['number']}}?</h1></div></div>
<div class="strip warning">{{!icon('alert')}}<div>This loop still has {{len(machines)}} active machine(s). Deleting it will <strong>deactivate</strong> them. Materials keep their data.</div></div>
<div class="card"><div class="table-wrap"><table class="data"><thead><tr><th>Machine</th><th>Description</th></tr></thead><tbody>
  % for m in machines:
  <tr><td><strong>{{m['code']}}</strong></td><td>{{m['description']}}</td></tr>
  % end
  </tbody></table></div></div>
<form method="post" action="/loops/{{loop['id']}}/delete" class="actions"><input type="hidden" name="confirm" value="1">
  <button class="btn negative emphasized">{{!icon('trash')}} Delete loop and deactivate machines</button><a class="btn" href="/loops">Cancel</a></form>
