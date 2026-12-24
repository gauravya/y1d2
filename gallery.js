// Opens drawings large. The address says which one is open (/#adding-leaving),
// so each drawing has its own link and the back button closes it.
const works = [...document.querySelectorAll('.things a')]
const names = works.map(work => work.pathname.split('/').pop().replace(/\.png$/, ''))
const gallery = document.querySelector('#gallery')
const display = gallery.querySelector('.display')
let current = 0

works.forEach((work, index) => {
  const thumb = work.querySelector('img')
  if (!thumb.alt) thumb.alt = names[index].replaceAll('-', ' ').replace(/^./, c => c.toUpperCase())
  work.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    history.pushState({ fromWall: true }, '', '#' + names[index])
    followAddress()
  })
})

function followAddress() {
  const index = names.indexOf(location.hash.slice(1))
  if (index < 0) return gallery.close()
  current = index
  const work = works[index]
  const drawing = new Image()
  drawing.alt = work.querySelector('img').alt
  drawing.src = work.href
  display.replaceChildren(drawing)
  gallery.querySelector('i').textContent = drawing.alt
  gallery.querySelector('small').textContent = work.dataset.date
    ? new Date(work.dataset.date).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
    : ''
  if (!gallery.open) gallery.showModal()
}

// Moving along replaces the address, so one press of back always returns to the wall.
function move(step) {
  const index = (current + step + works.length) % works.length
  history.replaceState(history.state, '', '#' + names[index])
  followAddress()
}

gallery.onclose = () => {
  if (!location.hash) return
  if (history.state?.fromWall) history.back()
  else history.replaceState(null, '', location.pathname)
}
window.addEventListener('popstate', followAddress)
if (location.hash) followAddress()

gallery.querySelector('.close').onclick = () => gallery.close()
gallery.querySelector('.previous').onclick = () => move(-1)
gallery.querySelector('.next').onclick = () => move(1)
gallery.onkeydown = event => {
  if (event.key === 'ArrowLeft') move(-1)
  if (event.key === 'ArrowRight') move(1)
}
gallery.onclick = event => {
  if (event.target === gallery || event.target === display) gallery.close()
  if (event.target.matches('img')) move(1)
}

let start
gallery.addEventListener('touchstart', event => {
  start = event.touches.length === 1 ? event.touches[0] : null
})
gallery.addEventListener('touchend', event => {
  if (!start) return
  const end = event.changedTouches[0]
  const dx = end.clientX - start.clientX
  const dy = end.clientY - start.clientY
  if (Math.abs(dx) > Math.max(50, Math.abs(dy) * 1.5)) {
    event.preventDefault()
    move(dx < 0 ? 1 : -1)
  }
  start = null
})
