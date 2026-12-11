import { FaArrowUp, FaMotorcycle } from 'react-icons/fa6'

function Footer() {
  return (
    <footer className="site-footer" id="about">
      <div className="page-wrap footer-inner">
        <a className="footer-brand" href="#top"><FaMotorcycle aria-hidden="true" /><span>UNIVERSAL<br /><b>TRIP PLANNER</b></span></a>
        <p>Route planning for riders who like to know the numbers before the road begins.</p>
        <div className="footer-meta"><span>React · Flask API · MongoDB</span><span>© {new Date().getFullYear()} Universal Trip Planner</span></div>
        <a className="back-top" href="#top" aria-label="Back to top"><FaArrowUp aria-hidden="true" /></a>
      </div>
    </footer>
  )
}

export default Footer